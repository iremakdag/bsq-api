"""BSQ API: a small web API around the BSQ (Biggest Square) C program."""

import logging
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import PlainTextResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.bsq_runner import (
    BsqCrashError,
    BsqTimeoutError,
    InvalidMapError,
    generate_map,
    solve_map,
)
from app.logging_config import setup_logging
from app.metrics import REQUEST_SECONDS, REQUESTS, SOLVE_SECONDS

log = logging.getLogger("bsq-api")

MAX_MAP_BYTES = 2_000_000  # 2 MB


def create_app(bsq_bin: str | None = None, timeout_s: float | None = None) -> FastAPI:
    setup_logging()
    bsq_bin = bsq_bin or os.getenv("BSQ_BIN", "bsq/bsq")
    timeout_s = timeout_s or float(os.getenv("BSQ_TIMEOUT_SECONDS", "10"))

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        log.info("bsq-api started", extra={"bsq_bin": bsq_bin, "timeout_s": timeout_s})
        yield
        log.info("bsq-api stopped")

    app = FastAPI(title="BSQ API", version=os.getenv("APP_VERSION", "dev"), lifespan=lifespan)

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """One log line per request; the level depends on the result."""
        started = time.perf_counter()
        response = await call_next(request)
        seconds = time.perf_counter() - started
        route = request.scope.get("route")
        path = route.path if route else "unmatched"
        REQUESTS.labels(request.method, path, str(response.status_code)).inc()
        REQUEST_SECONDS.labels(request.method, path).observe(seconds)
        fields = {
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
            "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        }
        if response.status_code >= 500:
            log.error("request failed", extra=fields)
        elif response.status_code >= 400:
            log.warning("request rejected", extra=fields)
        elif request.url.path not in (
            "/health",
            "/metrics",
        ):  # polled every few seconds; skip the noise
            log.info("request completed", extra=fields)
        return response

    @app.get("/health")
    def health():
        if not os.access(bsq_bin, os.X_OK):
            log.error("bsq binary missing", extra={"bsq_bin": bsq_bin})
            raise HTTPException(status_code=503, detail="bsq binary not found")
        return {"status": "ok"}

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @app.get("/generate", response_class=PlainTextResponse)
    def generate(
        lines: int = Query(9, ge=1, le=1000),
        cols: int = Query(27, ge=1, le=1000),
        density: float = Query(0.1, ge=0.0, le=1.0),
        seed: int | None = None,
    ):
        """Return a random map that can be sent to /solve."""
        return generate_map(lines, cols, density, seed)

    @app.post("/solve")
    async def solve(request: Request):
        """Body: a map in BSQ format (text/plain). Returns the map with the biggest square filled."""
        body = await request.body()
        if len(body) > MAX_MAP_BYTES:
            log.warning("map too large", extra={"bytes": len(body)})
            raise HTTPException(status_code=413, detail="map larger than 2 MB")
        map_text = body.decode(errors="replace")

        try:
            # BSQ is a blocking program; run it in a worker thread so other requests are not blocked
            result = await run_in_threadpool(solve_map, map_text, bsq_bin, timeout_s)
        except InvalidMapError:
            log.warning("invalid map", extra={"bytes": len(body), "first_line": map_text[:30]})
            raise HTTPException(status_code=422, detail="map error") from None
        except BsqTimeoutError:
            log.error("bsq timed out", extra={"bytes": len(body), "timeout_s": timeout_s})
            raise HTTPException(status_code=504, detail="solving took too long") from None
        except BsqCrashError as exc:
            log.error("bsq crashed", extra={"bytes": len(body), "error": str(exc)})
            raise HTTPException(status_code=500, detail="solver failed") from None

        SOLVE_SECONDS.observe(result.duration_ms / 1000)
        log.info(
            "map solved",
            extra={
                "lines": result.lines,
                "cols": result.cols,
                "square_size": result.square_size,
                "solve_ms": result.duration_ms,
            },
        )
        return {
            "lines": result.lines,
            "cols": result.cols,
            "square_size": result.square_size,
            "solve_ms": result.duration_ms,
            "solution": result.solved_map,
        }

    return app


app = create_app()
