from django.test import TestCase

# Create your tests here.

from django.contrib.auth.models import User, Group
from django.test import TestCase
from django.urls import reverse
from django.core.management import call_command
from .models import Profile


class AccountsTests(TestCase):
    def setUp(self):

        call_command("setup_groups")

        self.technician_group, _ = Group.objects.get_or_create(
            name="Technicians")

        self.manager_group, _ = Group.objects.get_or_create(
            name="Workshop Managers")

        self.technician = User.objects.create_user(
            username="technician",
            password="TestPassword123!")

        self.technician.groups.add(self.technician_group)

        Profile.objects.create(user=self.technician)

        self.manager = User.objects.create_user(
            username="manager",
            password="TestPassword123!")

        self.manager.groups.add(self.manager_group)

        Profile.objects.create(user=self.manager)

    def test_profile_created_for_user(self):
        self.assertTrue(Profile.objects.filter(user=self.technician).exists())

    def test_technician_belongs_to_correct_group(self):
        self.assertTrue(
            self.technician.groups.filter(name="Technicians").exists()
        )

    def test_manager_belongs_to_correct_group(self):
        self.assertTrue(
            self.manager.groups.filter(name="Workshop Managers").exists()
        )

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "technician",
                "password": "TestPassword123!",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.technician.pk)

    def test_login_with_invalid_password(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "technician",
                "password": "WrongPassword",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout(self):
        self.client.force_login(self.technician)

        response = self.client.post(reverse("accounts:logout"))

        self.assertEqual(response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile_page_requires_login(self):
        response = self.client.get(reverse("accounts:profile"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_technician_cannot_access_manager_only_supplier_creation(self):
        self.client.force_login(self.technician)

        response = self.client.get(reverse("suppliers:supplier_create"))

        self.assertEqual(response.status_code, 403)

    def test_manager_can_access_supplier_creation(self):
        self.client.force_login(self.manager)

        response = self.client.get(reverse("suppliers:supplier_create"))

        self.assertEqual(response.status_code, 200)

    def test_user_can_access_own_profile(self):
        self.client.force_login(self.technician)

        response = self.client.get(reverse("accounts:profile"))

        self.assertEqual(response.status_code, 200)
