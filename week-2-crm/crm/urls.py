from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView

from accounts.urls import api_urlpatterns as account_api_urlpatterns
from accounts.urls import page_urlpatterns as account_page_urlpatterns
from followups.urls import api_urlpatterns as followup_api_urlpatterns
from followups.urls import page_urlpatterns as followup_page_urlpatterns
from history.urls import api_urlpatterns as history_api_urlpatterns
from history.urls import page_urlpatterns as history_page_urlpatterns
from leads.urls import api_urlpatterns as lead_api_urlpatterns
from leads.urls import page_urlpatterns as lead_page_urlpatterns
from team.urls import api_urlpatterns as team_api_urlpatterns
from team.urls import page_urlpatterns as team_page_urlpatterns

urlpatterns = [
    path(
        "api/",
        include(
            (
                [
                    *account_api_urlpatterns,
                    *lead_api_urlpatterns,
                    *followup_api_urlpatterns,
                    *history_api_urlpatterns,
                    *team_api_urlpatterns,
                ],
                "api",
            )
        ),
    ),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    *account_page_urlpatterns,
    *lead_page_urlpatterns,
    *followup_page_urlpatterns,
    *history_page_urlpatterns,
    *team_page_urlpatterns,
]
