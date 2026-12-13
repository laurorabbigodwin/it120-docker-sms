from django.urls import path

from . import views

urlpatterns = [
    path("", views.send_view, name="send"),
    path("history/", views.history_view, name="history"),
    path("history/<int:pk>/delete/", views.delete_view, name="delete"),
    path("health/", views.health_view, name="health"),
]
