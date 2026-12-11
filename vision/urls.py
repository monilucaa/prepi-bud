from django.urls import path

from . import views

app_name = "vision"

urlpatterns = [
    path("setup/identity/", views.identity, name="identity"),
    path("setup/vision/", views.setup_vision, name="setup-vision"),
    path("vision/", views.my_vision, name="my-vision"),
    path("vision/identity/", views.identity_card, name="identity-card"),
    path("vision/areas/new/", views.area_new, name="area-new"),
    path("vision/areas/<int:pk>/", views.area, name="area"),
    path("vision/areas/<int:pk>/save/", views.area_save, name="area-save"),
    path("vision/areas/<int:pk>/rename/", views.area_rename, name="area-rename"),
    path("vision/areas/<int:pk>/remove/", views.area_remove, name="area-remove"),
]
