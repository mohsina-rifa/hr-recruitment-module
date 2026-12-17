"""Refuses an apply request whose body is too large before anything reads it (NFR5.16).

Listed before CsrfViewMiddleware, which reads the form body to find the CSRF token: a
guard placed after it would only run once the whole upload had been parsed. The limit
is the 5 MB CV plus 64 KiB for the text fields and the multipart framing. A body sent
without a true Content-Length still meets the CV size check after parsing.
"""

import re

from django.http import JsonResponse

from applications.cv import CV_MAX_BYTES
from applications.rules import CV_SIZE_MESSAGE
from applications.services import log_apply
from core.errors import INVALID_MESSAGE, Problem, error_body

BODY_LIMIT = CV_MAX_BYTES + 64 * 1024
API_PATH = re.compile(r"^/api/v1/public/jobs/(?P<job_id>\d+)/applications$")
PAGE_PATH = re.compile(r"^/jobs/\d+/apply$")
TOO_LARGE_MARK = "apply_body_too_large"
TOO_LARGE = Problem(422, "validation_error", INVALID_MESSAGE, {"cv": [CV_SIZE_MESSAGE]})


def _content_length(request) -> int:
    try:
        return int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        return 0


class ApplyBodyLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "POST" and _content_length(request) > BODY_LIMIT:
            api = API_PATH.match(request.path_info)
            if api:
                log_apply(int(api["job_id"]), TOO_LARGE.code)
                return JsonResponse(error_body(TOO_LARGE), status=TOO_LARGE.status)
            if PAGE_PATH.match(request.path_info):
                # The page view answers with the job page and the size message; it needs the
                # template, the session and the security headers of the normal chain.
                setattr(request, TOO_LARGE_MARK, True)
        return self.get_response(request)
