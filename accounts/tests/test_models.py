from django.test import TestCase
from django.db import IntegrityError, transaction

from accounts.models import User


class UserModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="test_customer",
            email="customer@example.com",
            password="TestPassword123"
        )

    def test_default_role(self):
        self.assertEqual(
            self.user.role,
            User.Role.CUSTOMER
        )

    def test_password_is_hashed(self):
        self.assertNotEqual(
            self.user.password,
            "TestPassword123"
        )
        self.assertTrue(
            self.user.check_password("TestPassword123")
        )

    def test_user_is_active_by_default(self):
        self.assertTrue(self.user.is_active)

    def test_duplicate_username_not_allowed(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    username="test_customer",
                    password="AnotherPassword123"
                )
