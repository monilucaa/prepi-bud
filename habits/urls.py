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
    path("plan/close/", views.plan_close, name="plan-close"),
    path("plan/check/<int:pk>/", views.plan_check, name="plan-check"),
    path("plan/entries/add/<int:pk>/", views.plan_entry_add, name="plan-entry-add"),
    path("plan/entries/<int:pk>/update/", views.plan_entry_update, name="plan-entry-update"),
    path("plan/entries/<int:pk>/remove/", views.plan_entry_remove, name="plan-entry-remove"),
]
