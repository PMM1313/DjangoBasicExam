from django.shortcuts import render
from django.contrib.auth.models import Group
# Create your views here.

from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import FormView, UpdateView

from .forms import RegisterForm, ProfileForm
from .models import Profile


class RegisterView(FormView):
    template_name = 'accounts/register.html'
    form_class = RegisterForm
    success_url = reverse_lazy('dashboard:home')

    def form_valid(self, form):
        user = form.save()

        Profile.objects.create(user=user)

        technician_group = Group.objects.get(name='Technicians')
        user.groups.add(technician_group)

        login(self.request, user)

        return super().form_valid(form)


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileForm
    template_name = 'accounts/profile_form.html'
    success_url = reverse_lazy('dashboard:home')

    def get_object(self, queryset=None):
        return self.request.user.profile
