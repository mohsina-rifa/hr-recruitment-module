from django.urls import path

from accounts import views

api_urlpatterns = [
    path("auth/login", views.login_view, name="api-login"),
    path("auth/logout", views.logout_view, name="api-logout"),
]

page_urlpatterns = [
    path("login/", views.login_page, name="login"),
    path("", views.home_page, name="home"),
]
