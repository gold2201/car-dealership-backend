import pytest
from django.urls import reverse
from rest_framework import status

from src.apps.promotions.models import Promotion


@pytest.mark.django_db
class TestPromotionViews:

    def test_list_promotions(self, api_client, promotion):
        url = reverse("promotion-list")

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["name"] == "Test Promo"

    def test_retrieve_promotion(self, api_client, promotion):
        url = reverse("promotion-detail", args=[promotion.id])

        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == "Test Promo"

    def test_create_promotion_supplier(self, auth_api_client, supplier_user, car_model):
        client = auth_api_client(supplier_user)
        url = reverse("promotion-list")

        data = {
            "owner_type": "user",
            "owner_id": supplier_user.id,
            "promotion_type": "SUPPLIER",
            "name": "New Promo",
            "description": "Discount description",
            "discount_percent": 20,
            "start_date": "2026-03-16",
            "end_date": "2026-03-20",
            "car_model": car_model.id,
            "car_brand": None
        }

        response = client.post(url, data, format="json")
        print(response.data)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["name"] == "New Promo"

    def test_create_promotion_customer_forbidden(self, auth_api_client, customer_user, car_model):
        client = auth_api_client(customer_user)
        url = reverse("promotion-list")

        data = {
            "owner_type": "user",
            "owner_id": customer_user.id,
            "promotion_type": "SUPPLIER",
            "name": "Test Promo",
            "description": "Test description",
            "discount_percent": 15,
            "start_date": "2020-03-15",
            "end_date": "2020-03-20",
            "car_model": car_model.id,
            "car_brand": None
        }

        response = client.post(url, data, format="json")

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_my_promotions(self, auth_api_client, supplier_user, promotion):
        client = auth_api_client(supplier_user)
        url = reverse("promotion-my-promotions")

        response = client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["name"] == promotion.name

    def test_update_promotion(self, auth_api_client, supplier_user, promotion):
        client = auth_api_client(supplier_user)
        url = reverse("promotion-detail", args=[promotion.id])

        data = {"discount_percent": 50}

        response = client.patch(url, data, format="json")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["discount_percent"] == 50

    def test_delete_promotion(self, auth_api_client, supplier_user, promotion):
        client = auth_api_client(supplier_user)
        url = reverse("promotion-detail", args=[promotion.id])

        response = client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert Promotion.objects.filter(id=promotion.id).exists()

        promotion.refresh_from_db()
        assert promotion.is_active == False

    def test_retrieve_promotion_not_found(self, api_client):
        url = reverse("promotion-detail", args=[999])

        response = api_client.get(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_promotion_forbidden(self, auth_api_client, dealership_user, promotion):
        client = auth_api_client(dealership_user)
        url = reverse("promotion-detail", args=[promotion.id])

        data = {"discount_percent": 60}

        response = client.patch(url, data, format="json")

        assert response.status_code == status.HTTP_403_FORBIDDEN

@pytest.mark.django_db
class TestPromotionModel:

    def test_str_with_car_model(self, promotion):
        result = str(promotion)
        assert "10% off" in result