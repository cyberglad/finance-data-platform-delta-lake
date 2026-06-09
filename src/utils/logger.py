"""Structured JSON logging — compatible with standard logging."""
import logging
import json
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        extra = {k: v for k, v in record.__dict__.items()
                 if k not in logging.LogRecord.__dict__ and
                 k not in ('msg', 'args', 'levelname', 'levelno', 'pathname',
                           'filename', 'module', 'exc_info', 'exc_text',
                           'stack_info', 'lineno', 'funcName', 'created',
                           'msecs', 'relativeCreated', 'thread', 'threadName',
                           'processName', 'process', 'name', 'message')}
        return json.dumps({
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            **extra,
        })


class ContextLogger:
    """Wrapper that accepts keyword arguments like structlog."""
    def __init__(self, name: str):
        self._log = logging.getLogger(name)
        if not self._log.handlers:
            h = logging.StreamHandler()
            h.setFormatter(JsonFormatter())
            self._log.addHandler(h)
            self._log.setLevel(logging.INFO)

    def _emit(self, level: int, msg: str, **kwargs):
        extra = kwargs
        record = self._log.makeRecord(
            self._log.name, level, "(unknown)", 0, msg, (), None, extra=extra
        )
        self._log.handle(record)

    def info(self, msg: str, **kwargs):  self._emit(logging.INFO, msg, **kwargs)
    def warning(self, msg: str, **kwargs): self._emit(logging.WARNING, msg, **kwargs)
    def error(self, msg: str, **kwargs): self._emit(logging.ERROR, msg, **kwargs)
    def debug(self, msg: str, **kwargs): self._emit(logging.DEBUG, msg, **kwargs)


def get_logger(name: str) -> ContextLogger:
    return ContextLogger(name)
