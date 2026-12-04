from django.test import TestCase

# Create your tests here.

from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase

from inventory.models import Category, Equipment
from .models import Supplier


class SupplierModelTests(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name="Tool Supplies Ltd",
            contact_person="John Smith",
            email="john@example.com",
            phone="0888123456",
            address="Sofia, Bulgaria",
        )

    def test_supplier_creation(self):
        self.assertEqual(self.supplier.name, "Tool Supplies Ltd")
        self.assertEqual(str(self.supplier), "Tool Supplies Ltd")

    def test_supplier_optional_fields_can_be_empty(self):
        supplier = Supplier.objects.create(name="New Supplier")

        self.assertEqual(supplier.email, "")
        self.assertEqual(supplier.phone, "")
        self.assertEqual(supplier.contact_person, "")

    def test_supplier_name_must_be_unique(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Supplier.objects.create(name="Tool Supplies Ltd")

    def test_supplier_ordering_by_name(self):
        Supplier.objects.create(name="Alpha Supplies")
        Supplier.objects.create(name="Zulu Supplies")

        suppliers = list(Supplier.objects.values_list("name", flat=True))

        self.assertEqual(
            suppliers,
            ["Alpha Supplies", "Tool Supplies Ltd", "Zulu Supplies"],
        )

    def test_supplier_can_be_assigned_to_equipment(self):
        category = Category.objects.create(name="Tools")

        equipment = Equipment.objects.create(
            name="Drill",
            serial_number="DRILL-001",
            category=category,
            quantity=5,
            minimum_stock=1,
            unit_price=Decimal("100.00"),
        )

        equipment.suppliers.add(self.supplier)

        self.assertIn(self.supplier, equipment.suppliers.all())
        self.assertIn(equipment, self.supplier.equipment.all())
