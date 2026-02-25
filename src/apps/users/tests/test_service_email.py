from rest_framework.test import APIClient

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from src.apps.users.models import User
from src.apps.users.services.email_service import generate_email_token


class VerifyEmailTests(APITestCase):
    def setUp(self):
        self.url = reverse("userauth-verify")
        self.user = User.objects.create_user(
            email="test@example.com",
            password="strong_password"
        )
        self.user.email_verified = False
        self.user.save()

    def test_verify_success(self):
        token = generate_email_token(self.user)

        response = self.client.get(self.url, {"token": token})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertTrue(self.user.email_verified)

    def test_verify_no_token(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    def test_verify_invalid_token(self):
        response = self.client.get(self.url, {"token": "invalid-token"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_user_not_found(self):
        fake_token = generate_email_token(self.user)
        self.user.delete()

        response = self.client.get(self.url, {"token": fake_token})

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

class ResendEmailTests(APITestCase):
    def setUp(self):
        self.url = reverse("userauth-resend-email-verify")
        self.user = User.objects.create_user(
            email="test@example.com",
            password="strong_password"
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_resend_email_success(self):
        self.user.email_verified = False
        self.user.save()

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("message", response.data)

    def test_resend_email_already_verified(self):
        self.user.email_verified = True
        self.user.save()

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_resend_email_unauthorized(self):
        client = APIClient()
        response = client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

class ResendEmailThrottleTests(APITestCase):
    def setUp(self):
        self.url = reverse("userauth-resend-email-verify")
        self.user = User.objects.create_user(
            email="test@example.com",
            password="strong_password"
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_resend_email_throttled(self):
        self.user.email_verified = False
        self.user.save()

        self.client.post(self.url)
        self.client.post(self.url)
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)