import json
import logging

_STANDARD_LOG_FIELDS = set(logging.makeLogRecord({}).__dict__) | {
    "message",
    "asctime",
    "taskName",
}


class StructuredLogFilter(logging.Filter):
    """Append logger extra fields so job and inference context is visible."""

    def filter(self, record):
        if getattr(record, "_structured_appended", False):
            return True

        extras = {
            key: value
            for key, value in record.__dict__.items()
            if key not in _STANDARD_LOG_FIELDS and not key.startswith("_")
        }
        if extras:
            record.msg = (
                f"{record.getMessage()} "
                f"{json.dumps(extras, default=str, sort_keys=True)}"
            )
            record.args = ()
            record._structured_appended = True
        return True


def configure_logging():
    root = logging.getLogger()
    if not root.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s %(message)s",
        )

    app_logger = logging.getLogger("app")
    app_logger.setLevel(logging.INFO)
    if not any(isinstance(item, StructuredLogFilter) for item in app_logger.filters):
        app_logger.addFilter(StructuredLogFilter())
