from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView

from accounts.urls import api_urlpatterns, page_urlpatterns

urlpatterns = [
    path("api/", include((api_urlpatterns, "api"))),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    *page_urlpatterns,
]
