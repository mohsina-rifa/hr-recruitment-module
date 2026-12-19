"""Test-only routes that exercise the permission layer, error handler and 409 shape over HTTP.

No product endpoint is added: U1 has no lead or follow-up records yet, so these probes stand in
for the records that U2 and U3 will own. They are used only by test_permission_probe.py.
"""

from types import SimpleNamespace

from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import SessionUserAuthentication
from accounts.models import Role
from accounts.permissions import require_owner, require_role
from crm.api_errors import Conflict
from crm.urls import urlpatterns as project_urlpatterns


class ProbeView(APIView):
    authentication_classes = [SessionUserAuthentication]
    permission_classes = []


class OwnedRecordProbe(ProbeView):
    def get(self, request, owner_id):
        require_owner(request.user, SimpleNamespace(owner_id=owner_id))
        return Response({"ok": True})


class ManagerOnlyProbe(ProbeView):
    def get(self, request):
        require_role(request.user, Role.MANAGER)
        return Response({"ok": True})


class SalespersonOnlyProbe(ProbeView):
    def get(self, request):
        require_role(request.user, Role.SALESPERSON)
        return Response({"ok": True})


class ConflictProbe(ProbeView):
    def get(self, request):
        raise Conflict("A follow-up already exists at this time.", conflicts=[])


class CrashProbe(ProbeView):
    def get(self, request):
        raise RuntimeError("internal-secret-detail")


urlpatterns = [
    path("api/_probe/owned/<int:owner_id>", OwnedRecordProbe.as_view()),
    path("api/_probe/manager-only", ManagerOnlyProbe.as_view()),
    path("api/_probe/salesperson-only", SalespersonOnlyProbe.as_view()),
    path("api/_probe/conflict", ConflictProbe.as_view()),
    path("api/_probe/crash", CrashProbe.as_view()),
    *project_urlpatterns,
]
