"""Test-only URLs: the project routes plus two endpoints that exist only for tests.

U1 has no interviewer-only endpoint yet (they arrive in u5-interviews) and no
endpoint that fails on purpose, so AC1.3.4 and AC1.3.5 use these.
"""

from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView

from config.urls import urlpatterns as project_urlpatterns
from core.auth import IsInterviewer, IsRecruiter


class InterviewerOnlyView(APIView):
    permission_classes = [IsInterviewer]

    def get(self, request):
        return Response({"ok": True})


class FailingView(APIView):
    permission_classes = [IsRecruiter]

    def get(self, request):
        raise RuntimeError("internal detail that must never reach the client")


urlpatterns = [
    *project_urlpatterns,
    path("api/v1/test/interviewer-only", InterviewerOnlyView.as_view()),
    path("api/v1/test/failing", FailingView.as_view()),
]
