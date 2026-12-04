
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import RepairRecordForm
from .models import RepairRecord


class RepairListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    model = RepairRecord
    template_name = "maintenance/index.html"
    context_object_name = "repairs"
    permission_required = "maintenance.view_repairrecord"

    def get_queryset(self):
        return RepairRecord.objects.select_related("equipment")


class RepairCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = RepairRecord
    form_class = RepairRecordForm
    template_name = "maintenance/repair_form.html"
    permission_required = "maintenance.add_repairrecord"
    success_url = reverse_lazy("maintenance:index")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Report Equipment Problem"
        return context

    def form_valid(self, form):
        messages.success(
            self.request,
            "Repair record created successfully.",
        )
        return super().form_valid(form)


class RepairUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = RepairRecord
    form_class = RepairRecordForm
    template_name = "maintenance/repair_form.html"
    permission_required = "maintenance.change_repairrecord"
    success_url = reverse_lazy("maintenance:index")
    context_object_name = "repair"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Edit Repair Record"
        return context

    def form_valid(self, form):
        messages.success(
            self.request,
            "Repair record updated successfully.",
        )
        return super().form_valid(form)


class RepairDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView,
):
    model = RepairRecord
    template_name = "maintenance/repair_confirm_delete.html"
    permission_required = "maintenance.delete_repairrecord"
    success_url = reverse_lazy("maintenance:index")
    context_object_name = "repair"

    def form_valid(self, form):
        messages.success(
            self.request,
            "Repair record deleted successfully.",
        )
        return super().form_valid(form)
