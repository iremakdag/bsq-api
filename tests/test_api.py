"""Tests for the web API (needs `make build` first, because /solve runs the real C program)."""

import json
import logging
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.logging_config import JsonFormatter
from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent
BSQ_BIN = str(ROOT / "bsq" / "bsq")
EXAMPLE = (ROOT / "maps" / "example.map").read_text()


@pytest.fixture()
def client():
    return TestClient(create_app(bsq_bin=BSQ_BIN, timeout_s=5))


def test_health_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_health_fails_when_bsq_binary_missing():
    r = TestClient(create_app(bsq_bin="/nonexistent/bsq")).get("/health")
    assert r.status_code == 503


def test_solve_example_map(client):
    r = client.post("/solve", content=EXAMPLE, headers={"Content-Type": "text/plain"})
    assert r.status_code == 200
    body = r.json()
    assert body["square_size"] == 7
    assert body["lines"] == 9
    assert body["cols"] == 27
    assert body["solution"] == (ROOT / "maps" / "example.solved").read_text()


def test_solve_invalid_map_returns_422(client):
    r = client.post("/solve", content="this is not a map\n")
    assert r.status_code == 422
    assert r.json()["detail"] == "map error"


def test_solve_rejects_too_large_body(client):
    r = client.post("/solve", content="." * 2_000_001)
    assert r.status_code == 413


def test_solve_timeout_returns_504():
    slow_client = TestClient(create_app(bsq_bin=BSQ_BIN, timeout_s=0.001))
    big_map = slow_client.get("/generate", params={"lines": 300, "cols": 300, "seed": 1}).text
    assert slow_client.post("/solve", content=big_map).status_code == 504


def test_generate_returns_valid_map(client):
    r = client.get("/generate", params={"lines": 5, "cols": 8, "density": 0.2, "seed": 42})
    assert r.status_code == 200
    rows = r.text.rstrip("\n").split("\n")
    assert rows[0] == "5.ox"
    assert len(rows) == 6
    assert all(len(row) == 8 and set(row) <= {".", "o"} for row in rows[1:])


def test_generated_map_can_be_solved(client):
    generated = client.get("/generate", params={"lines": 20, "cols": 20, "seed": 7}).text
    r = client.post("/solve", content=generated)
    assert r.status_code == 200
    assert r.json()["square_size"] >= 1


@pytest.mark.parametrize("params", [{"lines": 0}, {"cols": 1001}, {"density": 1.5}])
def test_generate_rejects_bad_parameters(client, params):
    assert client.get("/generate", params=params).status_code == 422


def test_log_lines_are_json_with_level_and_extra_fields():
    record = logging.makeLogRecord(
        {"name": "bsq-api", "levelname": "WARNING", "msg": "invalid map", "bytes": 12}
    )
    entry = json.loads(JsonFormatter(service="bsq-api", student="12345").format(record))
    assert entry["level"] == "warning"
    assert entry["message"] == "invalid map"
    assert entry["bytes"] == 12
    assert entry["student"] == "12345"


def test_metrics_endpoint_counts_requests(client):
    client.post("/solve", content=EXAMPLE)
    client.get("/does-not-exist")
    body = client.get("/metrics").text
    assert 'bsq_http_requests_total{method="POST",path="/solve",status="200"}' in body
    assert 'path="unmatched"' in body
    assert "bsq_solve_duration_seconds_count" in body
