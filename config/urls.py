from django.urls import include, path

urlpatterns = [
    path("", include("core.urls")),
    path("", include("onboarding.urls")),
    path("", include("vision.urls")),
    path("", include("goals.urls")),
    path("", include("habits.urls")),
]
