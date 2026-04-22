import json
import logging
from datetime import datetime, timezone


_LOGGING_CONFIGURED = False


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        event_name = getattr(record, "event_name", None)
        if event_name:
            payload["event"] = event_name

        event_fields = getattr(record, "event_fields", None)
        if event_fields:
            payload.update(event_fields)

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=True, default=str)


def setup_logging(level: str = "INFO") -> None:
    global _LOGGING_CONFIGURED
    if _LOGGING_CONFIGURED:
        return

    root_logger = logging.getLogger()
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(level.upper())
    _LOGGING_CONFIGURED = True


def log_event(logger: logging.Logger, event_name: str, **event_fields: object) -> None:
    logger.info(
        event_name,
        extra={
            "event_name": event_name,
            "event_fields": event_fields,
        },
    )

