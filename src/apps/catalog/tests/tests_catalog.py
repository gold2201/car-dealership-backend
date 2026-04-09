from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

from src.apps.catalog.models import CarBrand, CarModel


class CarBrandAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.brand1 = CarBrand.objects.create(name="BMW")
        self.brand2 = CarBrand.objects.create(name="AUDI")

        User = get_user_model()
        self.admin = User.objects.create_superuser(
            email="test@gmail.com",
            password="strong_password",
        )

        self.list_url = reverse("car-brand-list")
        self.detail_url = reverse("car-brand-detail", kwargs={"pk": self.brand1.pk})

    def test_get_brand_list(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_car_brand_list_ordering(self):
        response = self.client.get(self.list_url + "?ordering=name")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["name"], "AUDI")

    def test_create_brand_forbidden(self):
        data = {"name": "Tets"}

        response = self.client.post(self.list_url, data=data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_brand_success(self):
        self.client.force_authenticate(self.admin)

        data = {"name": "Test"}
        response = self.client.post(self.list_url, data=data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CarBrand.objects.count(), 3)

    def test_get_brand_detail(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.brand1.name)

    def test_update_brand_admin(self):
        self.client.force_authenticate(self.admin)

        data = {"name": "BMW Updated"}

        response = self.client.put(self.detail_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "BMW Updated")

    def test_delete_brand_admin(self):
        self.client.force_authenticate(self.admin)

        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(CarBrand.objects.filter().exists())
        self.brand1.refresh_from_db()
        self.assertFalse(self.brand1.is_active)

    def test_brand_not_found(self):
        url = reverse("car-brand-detail", args=[999])

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

class CarModelAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.brand = CarBrand.objects.create(name="BMW")

        self.model = CarModel.objects.create(
            brand=self.brand,
            name="M3",
            year="2020-03-11",
            engine_type="PETROL",
            horse_power=450,
            body_type="SEDAN",
        )

        User = get_user_model()
        self.admin = User.objects.create_superuser(
            email="admin@test.com",
            password="admin123"
        )

        self.list_url = reverse("car-model-list")
        self.detail_url = reverse("car-model-detail", args=[self.model.id])

    def test_get_model_list(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_create_model_forbidden(self):
        data = {
            "brand_id": self.brand.id,
            "name": "X5",
            "year": 2022,
            "engine_type": "diesel",
            "horse_power": 300,
            "body_type": "suv"
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_model_admin(self):
        self.client.force_authenticate(self.admin)

        data = {
            "brand_id": self.brand.id,
            "name": "X5",
            "year": "2021-03-11",
            "engine_type": "DIESEL",
            "horse_power": 300,
            "body_type": "SUV"
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CarModel.objects.count(), 2)

    def test_get_model_detail(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "M3")

    def test_delete_model_admin(self):
        self.client.force_authenticate(self.admin)

        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(CarModel.objects.filter().exists())
        self.model.refresh_from_db()
        self.assertFalse(self.model.is_active)

