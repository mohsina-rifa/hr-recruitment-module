from django.urls import path

from leads import pages, views

api_urlpatterns = [
    path("leads", views.LeadListView.as_view(), name="lead-list"),
    # The id is read as text so a non-numeric id answers with the JSON 404, not an HTML page.
    path("leads/<str:lead_id>", views.LeadDetailView.as_view(), name="lead-detail"),
    path("leads/<str:lead_id>/reassign", views.LeadReassignView.as_view(), name="lead-reassign"),
    path("salespeople", views.SalespeopleView.as_view(), name="salespeople"),
]

page_urlpatterns = [
    path("leads/", pages.lead_list_page, name="lead-list"),
    path("leads/new/", pages.lead_create_page, name="lead-create"),
    path("leads/<int:lead_id>/", pages.lead_detail_page, name="lead-detail"),
]
