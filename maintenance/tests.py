from django.test import TestCase

# Create your tests here.

from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from inventory.models import Category, Equipment
from .models import RepairRecord


class RepairRecordModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Tools")

        self.equipment = Equipment.objects.create(
            name="Drill",
            serial_number="DRILL-001",
            category=self.category,
            quantity=5,
            minimum_stock=1,
            unit_price=Decimal("100.00"),
        )

    def test_create_repair_record(self):
        repair = RepairRecord.objects.create(
            equipment=self.equipment,
            problem_description="Motor is not working",
        )

        self.assertEqual(repair.status, RepairRecord.Status.REPORTED)
        self.assertEqual(repair.repair_cost, Decimal("0"))
        self.assertEqual(str(repair), "Drill - Reported")

    def test_completed_repair_requires_completion_date(self):
        repair = RepairRecord(
            equipment=self.equipment,
            problem_description="Broken motor",
            status=RepairRecord.Status.COMPLETED,
        )

        with self.assertRaises(ValidationError) as context:
            repair.full_clean()

        self.assertIn("date_completed", context.exception.message_dict)

    def test_completion_date_cannot_be_before_report_date(self):
        repair = RepairRecord(
            equipment=self.equipment,
            problem_description="Broken motor",
            date_reported=timezone.localdate(),
            date_completed=timezone.localdate() - timedelta(days=1),
        )

        with self.assertRaises(ValidationError) as context:
            repair.full_clean()

        self.assertIn("date_completed", context.exception.message_dict)

    def test_completed_repair_with_valid_date(self):
        today = timezone.localdate()

        repair = RepairRecord(
            equipment=self.equipment,
            problem_description="Broken motor",
            status=RepairRecord.Status.COMPLETED,
            date_reported=today,
            date_completed=today,
        )

        repair.full_clean()
        repair.save()

        self.assertEqual(repair.status, RepairRecord.Status.COMPLETED)

    def test_repair_can_be_in_progress(self):
        repair = RepairRecord.objects.create(
            equipment=self.equipment,
            problem_description="Broken motor",
            status=RepairRecord.Status.IN_PROGRESS,
        )

        self.assertEqual(repair.status, RepairRecord.Status.IN_PROGRESS)

    def test_repair_cost_cannot_be_negative(self):
        repair = RepairRecord(
            equipment=self.equipment,
            problem_description="Broken motor",
            repair_cost=Decimal("-10.00"),
        )

        with self.assertRaises(ValidationError):
            repair.full_clean()
