from django.test import TestCase

# Create your tests here.

from decimal import Decimal

from django.contrib.auth.models import User, Group
from django.test import TestCase
from django.urls import reverse

from inventory.models import Category, Equipment
from suppliers.models import Supplier
from maintenance.models import RepairRecord


class DashboardViewTests(TestCase):
    def setUp(self):
        self.technician_group, _ = Group.objects.get_or_create(
            name="Technicians"
        )

        self.user = User.objects.create_user(
            username="dashboard_user",
            password="TestPassword123!",
        )
        self.user.groups.add(self.technician_group)

        self.category = Category.objects.create(name="Tools")

        self.equipment = Equipment.objects.create(
            name="Drill",
            serial_number="DRILL-001",
            category=self.category,
            quantity=2,
            minimum_stock=5,
            unit_price=Decimal("100.00"),
        )

        self.supplier = Supplier.objects.create(
            name="Tool Supplies Ltd"
        )

        self.repair = RepairRecord.objects.create(
            equipment=self.equipment,
            problem_description="Broken motor",
            repair_cost=Decimal("50.00"),
        )

    def test_dashboard_returns_success(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.status_code, 200)

    def test_dashboard_uses_correct_template(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:home"))

        self.assertTemplateUsed(response, "dashboard/home.html")

    def test_dashboard_displays_statistics(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.context["category_count"], 1)
        self.assertEqual(response.context["equipment_count"], 1)
        self.assertEqual(response.context["stock_quantity"], 2)
        self.assertEqual(response.context["supplier_count"], 1)

    def test_dashboard_displays_low_stock_count(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.context["low_stock_count"], 1)

    def test_dashboard_displays_open_repairs(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.context["open_repairs_count"], 1)

    def test_dashboard_displays_maintenance_cost(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(
            response.context["total_maintenance_cost"],
            Decimal("50.00"),
        )
