
from django.urls import path

from .views import (
    RepairListView,
    RepairCreateView,
    RepairUpdateView,
    RepairDeleteView,
)

app_name = "maintenance"

urlpatterns = [
    path("", RepairListView.as_view(), name="index"),
    path("add/", RepairCreateView.as_view(), name="repair_create"),
    path("<int:pk>/edit/", RepairUpdateView.as_view(), name="repair_update"),
    path("<int:pk>/delete/", RepairDeleteView.as_view(), name="repair_delete"),
]
