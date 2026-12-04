
from django.urls import path
from .views import EquipmentListAPIView
from .views import (
    EquipmentListView,
    CategoryListView,
    CategoryCreateView,
    CategoryUpdateView,
    CategoryDeleteView,
    EquipmentCreateView,
    EquipmentUpdateView,
    EquipmentDeleteView,
    StockMovementListView,
    StockMovementCreateView,
    StockMovementDeleteView)

app_name = 'inventory'

urlpatterns = [
    path('', EquipmentListView.as_view(), name='index'),

    # Categories
    path('categories/', CategoryListView.as_view(), name='categories'),
    path('categories/add/', CategoryCreateView.as_view(), name='category_create'),
    path('categories/<int:pk>/edit/', CategoryUpdateView.as_view(), name='category_update'),
    path('categories/<int:pk>/delete/', CategoryDeleteView.as_view(), name='category_delete'),

    # Equipment
    path('equipment/add/', EquipmentCreateView.as_view(), name='equipment_create'),
    path('equipment/<int:pk>/edit/', EquipmentUpdateView.as_view(), name='equipment_update'),
    path('equipment/<int:pk>/delete/', EquipmentDeleteView.as_view(), name='equipment_delete'),

    # Stock movements
    path('stock-movements/', StockMovementListView.as_view(), name='stock_movements'),
    path('stock-movements/add/', StockMovementCreateView.as_view(), name='stock_movement_create'),
    path('stock-movements/<int:pk>/delete/', StockMovementDeleteView.as_view(), name='stock_movement_delete'),

    # API
    path("api/equipment/", EquipmentListAPIView.as_view(), name="api_equipment"),
]
