from django.urls import path

from team import pages, views

api_urlpatterns = [
    path("team", views.TeamView.as_view(), name="team-api"),
]

page_urlpatterns = [
    path("team/", pages.team_page_view, name="team-page"),
]
