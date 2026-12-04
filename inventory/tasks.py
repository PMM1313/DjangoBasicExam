from celery import shared_task
from django.db import models

from .models import Equipment, LowStockNotification


@shared_task
def check_low_stock():
    low_stock_items = Equipment.objects.filter(
        quantity__lt=models.F("minimum_stock")
    ).select_related("category")

    notifications_created = 0

    for equipment in low_stock_items:
        notification, created = LowStockNotification.objects.get_or_create(
            equipment=equipment,
            is_read=False,
            defaults={
                "message": (
                    f"Low stock alert: {equipment.name} has "
                    f"{equipment.quantity} items remaining. "
                    f"Minimum stock is {equipment.minimum_stock}."
                )
            },
        )

        if created:
            notifications_created += 1

    return notifications_created
