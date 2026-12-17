"""Pages: sign-in and the interviewer's screen shell."""

from django.shortcuts import redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie

from core.auth import HOME_BY_ROLE, INTERVIEWER, staff_page_required


@ensure_csrf_cookie
def login_page(request):
    if request.user.is_authenticated:
        return redirect(HOME_BY_ROLE[request.user.role])
    return render(request, "login.html")


@ensure_csrf_cookie
@staff_page_required(INTERVIEWER)
def my_interviews_page(request):
    # The interview list itself arrives in u5-interviews.
    return render(request, "interviewer/my_interviews.html")
