from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from .permissions import EquipmentViewPermissions
from django.db import transaction
from .tasks import check_low_stock
from .serializers import EquipmentSerializer
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Count, F
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import CategoryForm, EquipmentForm, StockMovementForm
from .models import Category, Equipment, StockMovement


# EQUIPMENT LIST

class EquipmentListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView
):
    model = Equipment
    template_name = 'inventory/index.html'
    context_object_name = 'equipment_list'
    permission_required = 'inventory.view_equipment'

    def get_queryset(self):
        equipment = Equipment.objects.select_related(
            'category'
        ).prefetch_related('suppliers')

        if self.request.GET.get('low_stock') == '1':
            equipment = equipment.filter(
                quantity__lt=F('minimum_stock')
            )

        return equipment

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['low_stock_only'] = (
            self.request.GET.get('low_stock') == '1'
        )
        return context


# CATEGORY CRUD

class CategoryListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView
):
    model = Category
    template_name = 'inventory/category_list.html'
    context_object_name = 'categories'
    permission_required = 'inventory.view_category'

    def get_queryset(self):
        return Category.objects.annotate(
            equipment_count=Count('equipment')
        )


class CategoryCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView
):
    model = Category
    form_class = CategoryForm
    template_name = 'inventory/category_form.html'
    permission_required = 'inventory.add_category'
    success_url = reverse_lazy('inventory:categories')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Category'
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Category created successfully.')
        return super().form_valid(form)


class CategoryUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView
):
    model = Category
    form_class = CategoryForm
    template_name = 'inventory/category_form.html'
    permission_required = 'inventory.change_category'
    success_url = reverse_lazy('inventory:categories')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Category'
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Category updated successfully.')
        return super().form_valid(form)


class CategoryDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView
):
    model = Category
    template_name = 'inventory/category_confirm_delete.html'
    permission_required = 'inventory.delete_category'
    success_url = reverse_lazy('inventory:categories')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                'Category deleted successfully.'
            )
            return response
        except ProtectedError:
            messages.error(
                self.request,
                'This category cannot be deleted because equipment '
                'is assigned to it.'
            )
            return redirect(self.success_url)


# EQUIPMENT CRUD

class EquipmentCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView
):
    model = Equipment
    form_class = EquipmentForm
    template_name = 'inventory/equipment_form.html'
    permission_required = 'inventory.add_equipment'
    success_url = reverse_lazy('inventory:index')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Equipment'
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Equipment added successfully.')
        return super().form_valid(form)


class EquipmentUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView
):
    model = Equipment
    form_class = EquipmentForm
    template_name = 'inventory/equipment_form.html'
    permission_required = 'inventory.change_equipment'
    success_url = reverse_lazy('inventory:index')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Equipment'
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Equipment updated successfully.')
        return super().form_valid(form)


class EquipmentDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView
):
    model = Equipment
    template_name = 'inventory/equipment_confirm_delete.html'
    permission_required = 'inventory.delete_equipment'
    success_url = reverse_lazy('inventory:index')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                'Equipment deleted successfully.'
            )
            return response
        except ProtectedError:
            messages.error(
                self.request,
                'This equipment cannot be deleted because related '
                'stock movements or repair records exist.'
            )
            return redirect(self.success_url)


# STOCK MOVEMENTS

class StockMovementListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView
):
    model = StockMovement
    template_name = 'inventory/stock_movement_list.html'
    context_object_name = 'movements'
    permission_required = 'inventory.view_stockmovement'

    def get_queryset(self):
        return StockMovement.objects.select_related('equipment')


class StockMovementCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView
):
    model = StockMovement
    form_class = StockMovementForm
    template_name = 'inventory/stock_movement_form.html'
    permission_required = 'inventory.add_stockmovement'
    success_url = reverse_lazy('inventory:stock_movements')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Record Stock Movement'
        return context

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            transaction.on_commit(lambda: check_low_stock.delay())
            messages.success(
                self.request,
                'Stock movement recorded successfully.'
            )
            return response
        except ValidationError as error:
            form.add_error(None, error)
            return self.form_invalid(form)


class StockMovementDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView
):
    model = StockMovement
    template_name = 'inventory/stock_movement_confirm_delete.html'
    context_object_name = 'movement'
    permission_required = 'inventory.delete_stockmovement'
    success_url = reverse_lazy('inventory:stock_movements')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                'Stock movement deleted and stock adjusted.'
            )
            return response
        except ValidationError as error:
            messages.error(self.request, error)
            return redirect(self.success_url)


########### API #################
class EquipmentListAPIView(ListAPIView):
    serializer_class = EquipmentSerializer

    permission_classes = [
        IsAuthenticated,
        EquipmentViewPermissions,
    ]

    queryset = Equipment.objects.select_related(
        "category"
    ).prefetch_related(
        "suppliers"
    ).all()

############ END API ################