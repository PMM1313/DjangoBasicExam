from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'position')
    search_fields = ('user__username', 'phone_number')
    list_filter = ('position',)
    list_editable = ('position',)