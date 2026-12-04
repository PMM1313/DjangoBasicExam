from django.test import TestCase

# Create your tests here.

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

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
