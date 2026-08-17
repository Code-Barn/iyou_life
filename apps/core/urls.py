from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("memorial/create/", views.memorial_create, name="memorial_create"),
    path("memorial/<slug:slug>/", views.memorial_detail, name="memorial_detail"),
    path("memorial/<slug:slug>/edit/", views.memorial_edit, name="memorial_edit"),
    path("memorial/<slug:slug>/tribute/", views.memorial_tribute, name="memorial_tribute"),
    path("memorial/<slug:slug>/candle/", views.candle_light, name="candle_light"),
    path("memorial/<slug:slug>/claim/", views.memorial_claim, name="memorial_claim"),
    path("memorial/<slug:slug>/merge/", views.memorial_merge, name="memorial_merge"),
    path("memorial/<slug:slug>/lock/", views.memorial_lock_toggle, name="memorial_lock_toggle"),
    path("tribute/<uuid:tribute_id>/pin/", views.tribute_toggle_pin, name="tribute_toggle_pin"),
    path("tribute/<uuid:tribute_id>/hide/", views.tribute_toggle_hide, name="tribute_toggle_hide"),
]
