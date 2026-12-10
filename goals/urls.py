from django.urls import path

from . import views

app_name = "goals"

urlpatterns = [
    path("goals/", views.goal_list, name="list"),
    path("goals/new/", views.goal_new, name="new"),
    path("goals/<int:pk>/", views.goal_detail, name="detail"),
    path("goals/<int:pk>/edit/", views.goal_edit, name="edit"),
    path("goals/<int:pk>/status/", views.goal_status, name="status"),
    path("goals/<int:pk>/updates/", views.goal_update, name="update"),
    path("goals/<int:pk>/remove/", views.goal_remove, name="remove"),
]
