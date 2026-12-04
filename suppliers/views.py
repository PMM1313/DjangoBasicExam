
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import SupplierForm
from .models import Supplier


class SupplierListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView
):
    model = Supplier
    template_name = 'suppliers/index.html'
    context_object_name = 'suppliers'
    permission_required = 'suppliers.view_supplier'

    def get_queryset(self):
        return Supplier.objects.annotate(
            equipment_count=Count('equipment', distinct=True)
        )


class SupplierCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView
):
    model = Supplier
    form_class = SupplierForm
    template_name = 'suppliers/supplier_form.html'
    permission_required = 'suppliers.add_supplier'
    success_url = reverse_lazy('suppliers:index')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Supplier'
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Supplier added successfully.')
        return super().form_valid(form)


class SupplierUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView
):
    model = Supplier
    form_class = SupplierForm
    template_name = 'suppliers/supplier_form.html'
    permission_required = 'suppliers.change_supplier'
    success_url = reverse_lazy('suppliers:index')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Supplier'
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Supplier updated successfully.')
        return super().form_valid(form)


class SupplierDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView
):
    model = Supplier
    template_name = 'suppliers/supplier_confirm_delete.html'
    permission_required = 'suppliers.delete_supplier'
    success_url = reverse_lazy('suppliers:index')

    def form_valid(self, form):
        supplier = self.object

        if supplier.equipment.exists():
            messages.error(
                self.request,
                'Supplier cannot be deleted because it is assigned to equipment. '
                'Remove the supplier from that equipment first.',
            )
            return redirect(self.success_url)

        messages.success(self.request, 'Supplier deleted successfully.')
        return super().form_valid(form)
