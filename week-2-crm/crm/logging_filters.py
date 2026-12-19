"""Log filter that removes secret values before any log line is written (security-design S1.6).

It applies to every handler, so a new log call cannot bypass it.
"""

import logging
import re

_SECRET_PATTERN = re.compile(
    r"(?i)\b(password|passwd|token|cookie|sessionid|csrftoken|authorization)"
    r"(\s*[=:]\s*)([^\s,;&'\"}]+)"
)


def redact(text: str) -> str:
    return _SECRET_PATTERN.sub(lambda m: f"{m.group(1)}{m.group(2)}[redacted]", text)


class RedactSecretsFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact(record.getMessage())
        record.args = ()
        return True
