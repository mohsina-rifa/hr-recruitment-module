from django.urls import path

from followups import views

api_urlpatterns = [
    path(
        "leads/<str:lead_id>/follow-ups",
        views.LeadFollowUpsView.as_view(),
        name="lead-follow-ups",
    ),
    path(
        "follow-ups/<str:follow_up_id>/done",
        views.FollowUpDoneView.as_view(),
        name="follow-up-done",
    ),
    path(
        "follow-ups/<str:follow_up_id>/cancel",
        views.FollowUpCancelView.as_view(),
        name="follow-up-cancel",
    ),
    path(
        "follow-ups/<str:follow_up_id>/reschedule",
        views.FollowUpRescheduleView.as_view(),
        name="follow-up-reschedule",
    ),
]
