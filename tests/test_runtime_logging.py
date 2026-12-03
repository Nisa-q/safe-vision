"""Server exception records lose private details while operational logs remain."""

import logging

from safevision.__main__ import SafeExceptionFilter


def test_exception_record_discards_cached_traceback_message_and_arguments() -> None:
    error = RuntimeError("synthetic-private-detail")
    record = logging.LogRecord(
        "uvicorn.error",
        logging.ERROR,
        "synthetic-private-path",
        1,
        "Exception: %s",
        ("synthetic-private-argument",),
        (RuntimeError, error, None),
    )
    record.exc_text = "synthetic-cached-traceback"
    record.stack_info = "synthetic-stack"
    assert SafeExceptionFilter().filter(record)
    assert record.levelno == logging.ERROR
    assert record.getMessage() == '{"event":"runtime_exception","code":"INTERNAL_ERROR"}'
    assert record.args == ()
    assert record.exc_info is None
    assert record.exc_text is None
    assert record.stack_info is None


def test_lifecycle_log_is_preserved() -> None:
    record = logging.LogRecord(
        "uvicorn.error", logging.INFO, "", 1, "Started %s", ("server",), None
    )
    assert SafeExceptionFilter().filter(record)
    assert record.levelno == logging.INFO
    assert record.getMessage() == "Started server"
