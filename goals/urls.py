from django.urls import path

from . import views

app_name = "goals"

urlpatterns = [
    path("goals/", views.goal_list, name="list"),
    path("goals/areas/<int:dimension_pk>/add/", views.goal_add, name="add"),
    path("goals/<int:pk>/", views.goal_detail, name="detail"),
    path("goals/<int:pk>/status/", views.goal_status, name="status"),
    path("goals/<int:pk>/updates/", views.goal_update, name="update"),
    path("goals/<int:pk>/remove/", views.goal_remove, name="remove"),
]
