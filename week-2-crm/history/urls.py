from django.urls import path

from history import pages, views

api_urlpatterns = [
    path("leads/<str:lead_id>/history", views.LeadHistoryView.as_view(), name="lead-history-api"),
    # No handler on this route: PUT, PATCH and DELETE answer 405 (BR5.10).
    path(
        "leads/<str:lead_id>/history/<str:event_id>",
        views.HistoryEntryView.as_view(),
        name="history-entry",
    ),
]

page_urlpatterns = [
    path("leads/<int:lead_id>/history/", pages.history_page_view, name="lead-history-page"),
]
