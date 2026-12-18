from django.urls import path

from accounts.api import LoginView, LogoutView, MeView
from accounts.views import login_page
from applications.api import (
    ApplicationCvView,
    ApplicationDetailView,
    ApplicationHistoryView,
    ApplicationListView,
    ApplicationMoveView,
    ApplyView,
)
from applications.views import apply_page, recruiter_applicants_page
from core.api import HealthView
from interviews.api import (
    InterviewCancelView,
    InterviewDetailView,
    InterviewerListView,
    InterviewListCreateView,
    MyInterviewCompleteView,
    MyInterviewDetailView,
    MyInterviewListView,
)
from interviews.views import my_interviews_page, recruiter_interviews_page
from jobs.api import (
    JobCloseView,
    JobDetailView,
    JobListCreateView,
    JobPublishView,
    JobReopenView,
    PublicJobDetailView,
    PublicJobListView,
)
from jobs.views import job_detail_page, job_list_page, recruiter_jobs_page
from offers.api import (
    ApplicationOfferListView,
    ClauseListView,
    OfferDetailView,
    OfferListView,
    OfferResponseView,
    OfferSendView,
    OfferWithdrawView,
)
from offers.views import offer_letter_page, recruiter_offers_page

api_patterns = [
    path("api/v1/health", HealthView.as_view(), name="health"),
    path("api/v1/auth/login", LoginView.as_view(), name="auth-login"),
    path("api/v1/auth/logout", LogoutView.as_view(), name="auth-logout"),
    path("api/v1/auth/me", MeView.as_view(), name="auth-me"),
    path("api/v1/jobs", JobListCreateView.as_view(), name="jobs"),
    path("api/v1/jobs/<int:job_id>", JobDetailView.as_view(), name="job-detail"),
    path("api/v1/jobs/<int:job_id>/publish", JobPublishView.as_view(), name="job-publish"),
    path("api/v1/jobs/<int:job_id>/close", JobCloseView.as_view(), name="job-close"),
    path("api/v1/jobs/<int:job_id>/reopen", JobReopenView.as_view(), name="job-reopen"),
    path("api/v1/public/jobs", PublicJobListView.as_view(), name="public-jobs"),
    path(
        "api/v1/public/jobs/<int:job_id>", PublicJobDetailView.as_view(), name="public-job-detail"
    ),
    path(
        "api/v1/public/jobs/<int:job_id>/applications",
        ApplyView.as_view(),
        name="public-job-applications",
    ),
    path("api/v1/applications", ApplicationListView.as_view(), name="applications"),
    path(
        "api/v1/applications/<int:application_id>",
        ApplicationDetailView.as_view(),
        name="application-detail",
    ),
    path(
        "api/v1/applications/<int:application_id>/moves",
        ApplicationMoveView.as_view(),
        name="application-moves",
    ),
    path(
        "api/v1/applications/<int:application_id>/history",
        ApplicationHistoryView.as_view(),
        name="application-history",
    ),
    path(
        "api/v1/applications/<int:application_id>/cv",
        ApplicationCvView.as_view(),
        name="application-cv",
    ),
    path("api/v1/interviews", InterviewListCreateView.as_view(), name="interviews"),
    path(
        "api/v1/interviews/<int:interview_id>",
        InterviewDetailView.as_view(),
        name="interview-detail",
    ),
    path(
        "api/v1/interviews/<int:interview_id>/cancel",
        InterviewCancelView.as_view(),
        name="interview-cancel",
    ),
    path("api/v1/my/interviews", MyInterviewListView.as_view(), name="my-interviews-api"),
    path(
        "api/v1/my/interviews/<int:interview_id>",
        MyInterviewDetailView.as_view(),
        name="my-interview-detail",
    ),
    path(
        "api/v1/my/interviews/<int:interview_id>/complete",
        MyInterviewCompleteView.as_view(),
        name="my-interview-complete",
    ),
    path("api/v1/users", InterviewerListView.as_view(), name="users"),
    path(
        "api/v1/applications/<int:application_id>/offers",
        ApplicationOfferListView.as_view(),
        name="application-offers",
    ),
    path("api/v1/offers", OfferListView.as_view(), name="offers"),
    path("api/v1/offers/<int:offer_id>", OfferDetailView.as_view(), name="offer-detail"),
    path("api/v1/offers/<int:offer_id>/send", OfferSendView.as_view(), name="offer-send"),
    path(
        "api/v1/offers/<int:offer_id>/response",
        OfferResponseView.as_view(),
        name="offer-response",
    ),
    path(
        "api/v1/offers/<int:offer_id>/withdraw",
        OfferWithdrawView.as_view(),
        name="offer-withdraw",
    ),
    path("api/v1/clauses", ClauseListView.as_view(), name="clauses"),
]

page_patterns = [
    path("", job_list_page, name="job-list"),
    path("jobs/<int:job_id>", job_detail_page, name="job-page"),
    path("jobs/<int:job_id>/apply", apply_page, name="job-apply"),
    path("login", login_page, name="login"),
    path("recruiter/", recruiter_jobs_page, name="recruiter"),
    path("recruiter/applicants", recruiter_applicants_page, name="recruiter-applicants"),
    path("recruiter/interviews", recruiter_interviews_page, name="recruiter-interviews"),
    path("my/interviews", my_interviews_page, name="my-interviews"),
    path("recruiter/offers", recruiter_offers_page, name="recruiter-offers"),
    path("offers/<int:offer_id>/letter", offer_letter_page, name="offer-letter"),
]

urlpatterns = api_patterns + page_patterns

# Plain pages for anything that is not an API answer (BR4.4): never a stack trace.
handler404 = "jobs.views.not_found_page"
handler500 = "jobs.views.server_error_page"
