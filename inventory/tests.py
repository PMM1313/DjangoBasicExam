from django.test import TestCase

# Create your tests here.

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import Group, Permission, User
from rest_framework import status
from rest_framework.test import APITestCase
from .models import LowStockNotification
from .tasks import check_low_stock
from django.urls import reverse
from .models import Category, Equipment, StockMovement


class CategoryModelTests(TestCase):
    def test_category_creation(self):
        category = Category.objects.create(
            name="Tools",
            description="Workshop tools",
        )

        self.assertEqual(str(category), "Tools")
        self.assertEqual(category.name, "Tools")

    def test_category_name_must_be_unique(self):
        Category.objects.create(name="Tools")

        with self.assertRaises(Exception):
            Category.objects.create(name="Tools")


class EquipmentModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Tools")
        self.equipment = Equipment.objects.create(
            name="Hammer",
            serial_number="HAM-001",
            category=self.category,
            quantity=5,
            minimum_stock=3,
            unit_price=Decimal("12.50"),
        )

    def test_equipment_creation(self):
        self.assertEqual(self.equipment.name, "Hammer")
        self.assertEqual(self.equipment.quantity, 5)
        self.assertEqual(str(self.equipment), "Hammer (HAM-001)")

    def test_equipment_is_not_low_stock(self):
        self.assertFalse(self.equipment.is_low_stock)

    def test_equipment_is_low_stock(self):
        self.equipment.quantity = 2
        self.assertTrue(self.equipment.is_low_stock)


class StockMovementModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Tools")
        self.equipment = Equipment.objects.create(
            name="Hammer",
            serial_number="HAM-001",
            category=self.category,
            quantity=10,
            minimum_stock=2,
            unit_price=Decimal("12.50"),
        )

    def test_receiving_stock_increases_quantity(self):
        StockMovement.objects.create(
            equipment=self.equipment,
            movement_type=StockMovement.MovementType.RECEIVED,
            quantity=5,
            reason="New delivery",
        )

        self.equipment.refresh_from_db()
        self.assertEqual(self.equipment.quantity, 15)

    def test_removing_stock_decreases_quantity(self):
        StockMovement.objects.create(
            equipment=self.equipment,
            movement_type=StockMovement.MovementType.REMOVED,
            quantity=4,
            reason="Used in repair",
        )

        self.equipment.refresh_from_db()
        self.assertEqual(self.equipment.quantity, 6)

    def test_cannot_remove_more_stock_than_available(self):
        with self.assertRaises(ValidationError):
            StockMovement.objects.create(
                equipment=self.equipment,
                movement_type=StockMovement.MovementType.REMOVED,
                quantity=11,
            )

        self.equipment.refresh_from_db()
        self.assertEqual(self.equipment.quantity, 10)

    def test_deleting_received_movement_reverses_quantity(self):
        movement = StockMovement.objects.create(
            equipment=self.equipment,
            movement_type=StockMovement.MovementType.RECEIVED,
            quantity=5,
        )

        movement.delete()

        self.equipment.refresh_from_db()
        self.assertEqual(self.equipment.quantity, 10)

    def test_deleting_removed_movement_restores_quantity(self):
        movement = StockMovement.objects.create(
            equipment=self.equipment,
            movement_type=StockMovement.MovementType.REMOVED,
            quantity=4,
        )

        movement.delete()

        self.equipment.refresh_from_db()
        self.assertEqual(self.equipment.quantity, 10)

    def test_existing_movement_cannot_be_edited(self):
        movement = StockMovement.objects.create(
            equipment=self.equipment,
            movement_type=StockMovement.MovementType.RECEIVED,
            quantity=5,
        )

        movement.quantity = 7

        with self.assertRaises(ValidationError):
            movement.save()

        self.equipment.refresh_from_db()
        self.assertEqual(self.equipment.quantity, 15)

    def test_cannot_delete_received_movement_if_stock_was_used(self):
        movement = StockMovement.objects.create(
            equipment=self.equipment,
            movement_type=StockMovement.MovementType.RECEIVED,
            quantity=5,
        )

        self.equipment.refresh_from_db()
        self.equipment.quantity = 2
        self.equipment.save(update_fields=["quantity"])

        with self.assertRaises(ValidationError):
            movement.delete()

        self.assertTrue(
            StockMovement.objects.filter(pk=movement.pk).exists()
        )


###### API TESTS ###########




class EquipmentAPITests(APITestCase):

    def setUp(self):
        self.category = Category.objects.create(name="API Tools")

        self.equipment = Equipment.objects.create(
            name="API Hammer",
            serial_number="API-001",
            category=self.category,
            quantity=10,
            minimum_stock=2,
            unit_price=Decimal("15.00"),
        )

        self.technician_group = Group.objects.create(name="Technicians")
        self.manager_group = Group.objects.create(name="Workshop Managers")

        self.view_permission = Permission.objects.get(
            content_type__app_label="inventory",
            codename="view_equipment",
        )

        self.technician_group.permissions.add(self.view_permission)
        self.manager_group.permissions.add(self.view_permission)

        self.technician = User.objects.create_user(
            username="api_technician",
            password="TestPassword123!",
        )
        self.technician.groups.add(self.technician_group)

        self.manager = User.objects.create_user(
            username="api_manager",
            password="TestPassword123!",
        )
        self.manager.groups.add(self.manager_group)

        self.url = reverse("inventory:api_equipment")

    def test_anonymous_user_cannot_access_api(self):
        response = self.client.get(self.url)

        self.assertIn(
            response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN],
        )

    def test_technician_can_access_api(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_manager_can_access_api(self):
        self.client.force_authenticate(user=self.manager)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_without_permission_cannot_access_api(self):
        user = User.objects.create_user(
            username="api_no_permission",
            password="TestPassword123!",
        )

        self.client.force_authenticate(user=user)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_api_returns_serialized_equipment(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        equipment_data = response.data[0]

        self.assertEqual(equipment_data["name"], "API Hammer")
        self.assertEqual(equipment_data["serial_number"], "API-001")
        self.assertEqual(equipment_data["category_name"], "API Tools")
        self.assertEqual(equipment_data["quantity"], 10)
        self.assertIn("supplier_names", equipment_data)
        self.assertIn("is_low_stock", equipment_data)

######### END API TESTS #############


######## ASYNC CELERY JOB TEST ##########


class LowStockNotificationTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Notification Tools")

        self.equipment = Equipment.objects.create(
            name="Low Stock Hammer",
            serial_number="LOW-001",
            category=self.category,
            quantity=1,
            minimum_stock=5,
            unit_price=Decimal("10.00"),
        )

    def test_task_creates_notification_for_low_stock(self):
        created_count = check_low_stock()

        self.assertEqual(created_count, 1)
        self.assertEqual(
            LowStockNotification.objects.filter(
                equipment=self.equipment,
                is_read=False,
            ).count(),
            1,
        )

    def test_task_does_not_create_duplicate_unread_notifications(self):
        check_low_stock()
        created_count = check_low_stock()

        self.assertEqual(created_count, 0)
        self.assertEqual(
            LowStockNotification.objects.filter(
                equipment=self.equipment,
                is_read=False,
            ).count(),
            1,
        )

    def test_task_does_not_notify_when_stock_is_sufficient(self):
        self.equipment.quantity = 10
        self.equipment.save()

        created_count = check_low_stock()

        self.assertEqual(created_count, 0)
        self.assertEqual(
            LowStockNotification.objects.count(),
            0,
        )

######## END #############################