from django.urls import path

from accounts.api import LoginView, LogoutView, MeView
from accounts.views import login_page, my_interviews_page
from core.api import HealthView
from jobs.api import JobDetailView, JobListCreateView, JobPublishView
from jobs.views import recruiter_jobs_page

api_patterns = [
    path("api/v1/health", HealthView.as_view(), name="health"),
    path("api/v1/auth/login", LoginView.as_view(), name="auth-login"),
    path("api/v1/auth/logout", LogoutView.as_view(), name="auth-logout"),
    path("api/v1/auth/me", MeView.as_view(), name="auth-me"),
    path("api/v1/jobs", JobListCreateView.as_view(), name="jobs"),
    path("api/v1/jobs/<int:job_id>", JobDetailView.as_view(), name="job-detail"),
    path("api/v1/jobs/<int:job_id>/publish", JobPublishView.as_view(), name="job-publish"),
]

page_patterns = [
    path("login", login_page, name="login"),
    path("recruiter/", recruiter_jobs_page, name="recruiter"),
    path("my/interviews", my_interviews_page, name="my-interviews"),
]

urlpatterns = api_patterns + page_patterns
