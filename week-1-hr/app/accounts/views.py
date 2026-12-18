"""Pages: sign-in. The interviewer's My interviews page lives in interviews.views."""

from django.shortcuts import redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie

from core.auth import HOME_BY_ROLE


@ensure_csrf_cookie
def login_page(request):
    if request.user.is_authenticated:
        return redirect(HOME_BY_ROLE[request.user.role])
    return render(request, "login.html")
