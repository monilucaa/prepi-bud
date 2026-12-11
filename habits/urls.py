from django.urls import path

from . import views

app_name = "habits"

urlpatterns = [
    path("habits/", views.habit_list, name="list"),
    path("setup/habits/", views.habit_setup, name="setup"),
    path("habits/new/", views.habit_new, name="new"),
    path("habits/adopt/<int:template_pk>/", views.habit_adopt, name="adopt"),
    path("habits/templates/<int:template_pk>/", views.template_card, name="template-card"),
    path("habits/<int:pk>/", views.habit_card, name="card"),
    path("habits/<int:pk>/save/", views.habit_save, name="save"),
    path("habits/<int:pk>/status/", views.habit_status, name="status"),
    path("habits/<int:pk>/remove/", views.habit_remove, name="remove"),
]
