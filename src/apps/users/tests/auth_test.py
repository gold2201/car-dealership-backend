from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from src.apps.users.models import User


class RegisterViewTest(APITestCase):
    def setUp(self):
        self.url = reverse("userauth-register")

    def test_register_success(self):
        data = {"email": "test@example.com", "password": "strong_password"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="test@example.com").exists())
        self.assertNotIn("password", response.data["user"])

    def test_register_duplicate_email(self):
        User.objects.create_user(email="test@example.com", password="strong_password")
        data = {"email": "test@example.com", "password": "strong_password"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_short_password(self):
        data = {"email": "test@example.com", "password": "123"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginViewTests(APITestCase):
    def setUp(self):
        self.url = reverse("userauth-login")
        self.user = User.objects.create_user(
            email="test@example.com", password="strong_password"
        )

    def test_login_success(self):
        data = {"email": "test@example.com", "password": "strong_password"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("has_profile", response.data)

    def test_login_invalid_credentials(self):
        data = {"email": "test@example.com", "password": "wrong_password"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_without_profile(self):
        data = {"email": "test@example.com", "password": "strong_password"}
        response = self.client.post(self.url, data, format="json")

        self.assertIn("has_profile", response.data)
        self.assertFalse(response.data["has_profile"])