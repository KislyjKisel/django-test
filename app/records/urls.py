from django.urls import path

from . import views

urlpatterns = [
    path("get/<int:unit_id>", views.get, name="get"),
    path("generate/<int:unit_id>", views.generate, name="generate"),
]
