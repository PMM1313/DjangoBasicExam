
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Create workshop user groups and assign permissions.'

    def handle(self, *args, **options):
        manager_group, _ = Group.objects.get_or_create(
            name='Workshop Managers'
        )

        technician_group, _ = Group.objects.get_or_create(
            name='Technicians'
        )

        # Managers receive all permissions for workshop models.
        manager_permissions = Permission.objects.filter(
            content_type__app_label__in=[
                'inventory',
                'maintenance',
                'suppliers',
            ]
        )

        manager_group.permissions.set(manager_permissions)

        # Technicians can view inventory and manage repair records.
        technician_permissions = Permission.objects.filter(
            content_type__app_label='inventory',
            content_type__model__in=['category', 'equipment'],
            codename__startswith='view_',
        )

        repair_permissions = Permission.objects.filter(
            content_type__app_label='maintenance',
            content_type__model='repairrecord',
            codename__in=[
                'view_repairrecord',
                'add_repairrecord',
                'change_repairrecord',
            ],
        )

        technician_group.permissions.set(
            list(technician_permissions) + list(repair_permissions)
        )

        self.stdout.write(
            self.style.SUCCESS(
                'Workshop Managers and Technicians groups created successfully.'
            )
        )
