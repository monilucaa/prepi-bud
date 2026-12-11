from django.urls import path

from . import views

app_name = "habits"

urlpatterns = [
    path("habits/", views.habit_list, name="list"),
    path("setup/habits/", views.habit_setup, name="setup"),
    path("habits/new/", views.habit_new, name="new"),
    path("habits/adopt/<int:template_pk>/", views.habit_adopt, name="adopt"),
    path("habits/<int:pk>/", views.habit_detail, name="detail"),
    path("habits/<int:pk>/frequency/", views.habit_frequency, name="frequency"),
    path("habits/<int:pk>/status/", views.habit_status, name="status"),
    path("habits/<int:pk>/remove/", views.habit_remove, name="remove"),
]
