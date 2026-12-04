
from django.urls import path

from .views import (
    SupplierListView,
    SupplierCreateView,
    SupplierUpdateView,
    SupplierDeleteView,
)

app_name = 'suppliers'

urlpatterns = [
    path('', SupplierListView.as_view(), name='index'),
    path('add/', SupplierCreateView.as_view(), name='supplier_create'),
    path('<int:pk>/edit/', SupplierUpdateView.as_view(), name='supplier_update'),
    path('<int:pk>/delete/', SupplierDeleteView.as_view(), name='supplier_delete'),
]
