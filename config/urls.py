from django.urls import include, path

urlpatterns = [
    path("", include("core.urls")),
    path("", include("onboarding.urls")),
    path("", include("vision.urls")),
]
