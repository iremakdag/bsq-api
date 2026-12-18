"""Structured JSON logging.

Every log line is one JSON object, for example:
{"time": "2026-12-18T13:05:12.345Z", "level": "info", "message": "map solved",
 "service": "bsq-api", "student": "...", "lines": 9, "cols": 27, "square_size": 7}

One object per line makes the logs easy to search and filter in Grafana Loki.
"""

import json
import logging
import os
import sys
from datetime import UTC, datetime

# Fields that every LogRecord has; anything else was passed with extra={...}
_STANDARD_FIELDS = set(vars(logging.makeLogRecord({}))) | {"message", "asctime", "color_message"}


class JsonFormatter(logging.Formatter):
    def __init__(self, service: str, student: str) -> None:
        super().__init__()
        self.service = service
        self.student = student

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname.lower(),
            "message": record.getMessage(),
            "logger": record.name,
            "service": self.service,
            "student": self.student,
        }
        for key, value in vars(record).items():
            if key not in _STANDARD_FIELDS:
                entry[key] = value
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


def setup_logging() -> None:
    """Send all logs (ours and uvicorn's) to stdout as JSON."""
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    formatter = JsonFormatter(
        service="bsq-api",
        student=os.getenv("STUDENT_ID", "not-set"),
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)

    # uvicorn has its own handlers; route them through ours instead
    for name in ("uvicorn", "uvicorn.error"):
        logger = logging.getLogger(name)
        logger.handlers = []
        logger.propagate = True
    # We write our own request log (with duration and status), so the default access log is not needed
    logging.getLogger("uvicorn.access").disabled = True
