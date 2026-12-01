from django.urls import path

from . import views

app_name = "onboarding"

urlpatterns = [
    path("welcome/<int:step>/", views.welcome, name="welcome"),
    path("setup/finish/", views.finish, name="finish"),
]
