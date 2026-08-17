from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("memorial/create/", views.memorial_create, name="memorial_create"),
    path("memorial/<slug:slug>/", views.memorial_detail, name="memorial_detail"),
    path("memorial/<slug:slug>/tribute/", views.memorial_tribute, name="memorial_tribute"),
    path("memorial/<slug:slug>/claim/", views.memorial_claim, name="memorial_claim"),
    path("memorial/<slug:slug>/merge/", views.memorial_merge, name="memorial_merge"),
]
