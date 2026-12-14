from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("today/", views.today, name="today"),
    path("progress/", views.progress, name="progress"),
    path("progress/recap/dismiss/", views.progress_dismiss_recap, name="progress-dismiss-recap"),
    path("health/", views.health, name="health"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("service-worker.js", views.service_worker, name="service-worker"),
]
