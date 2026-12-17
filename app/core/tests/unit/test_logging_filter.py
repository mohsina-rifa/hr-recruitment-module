"""BR2.5 and NFR6: log lines carry the request id and never personal data. No database."""

import json
import logging

from core.logging import REQUEST_ID, JsonFormatter, PersonalDataFilter, RequestIdFilter


def make_record(message="auth.login_failed", exc_info=None, **extra):
    record = logging.LogRecord("accounts.auth", logging.INFO, __file__, 1, message, None, exc_info)
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_personal_data_filter_drops_email_name_password_and_request():
    record = make_record(
        email="someone@acme.example",
        full_name="Someone",
        password="secret",
        request=object(),
        user_id=7,
    )

    assert PersonalDataFilter().filter(record) is True
    for key in ("email", "full_name", "password", "request"):
        assert not hasattr(record, key)
    assert record.user_id == 7


def test_request_id_filter_adds_the_current_request_id():
    token = REQUEST_ID.set("abc123")
    try:
        record = make_record()
        RequestIdFilter().filter(record)
    finally:
        REQUEST_ID.reset(token)

    assert record.request_id == "abc123"


def test_json_formatter_writes_one_json_line_with_level_logger_request_id_and_extras():
    record = make_record(user_id=7, request_id="abc123")

    line = JsonFormatter().format(record)

    entry = json.loads(line)
    assert "\n" not in line
    assert entry["level"] == "INFO"
    assert entry["logger"] == "accounts.auth"
    assert entry["request_id"] == "abc123"
    assert entry["message"] == "auth.login_failed"
    assert entry["user_id"] == 7


def test_json_formatter_never_writes_personal_keys_even_without_the_filter():
    record = make_record(email="someone@acme.example")

    assert "someone@acme.example" not in JsonFormatter().format(record)


def test_json_formatter_keeps_traceback_frames_but_not_the_exception_message():
    # The message comes from data, as in real code, so the frame's source line cannot show it.
    message = "someone@acme.example was rejected"
    try:
        raise ValueError(message)
    except ValueError as exc:
        record = make_record("server_error", exc_info=(type(exc), exc, exc.__traceback__))

    entry = json.loads(JsonFormatter().format(record))

    assert "test_logging_filter.py" in entry["traceback"]
    assert "someone@acme.example" not in json.dumps(entry)
