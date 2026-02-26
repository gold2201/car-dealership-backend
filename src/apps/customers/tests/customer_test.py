import pytest
from django.urls import reverse
from rest_framework import status
from decimal import Decimal

from src.apps.customers.models import CustomerProfile, Offer

pytestmark = pytest.mark.django_db


class TestCustomerProfileViewSet:

    def test_create_profile_success(self, api_client, user, profile_data):
        client = api_client(user)
        url = reverse("customer-profile-list")

        response = client.post(url, profile_data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert CustomerProfile.objects.filter(user=user).exists()
        assert response.data["first_name"] == profile_data["first_name"]
        assert response.data["last_name"] == profile_data["last_name"]
        assert response.data["phone_number"] == profile_data["phone_number"]

    def test_create_profile_unauthenticated(self, api_client, profile_data):
        client = api_client()
        url = reverse("customer-profile-list")

        response = client.post(url, profile_data, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_duplicate_profile(self, api_client, customer_user, profile_data):
        client = api_client(customer_user)
        url = reverse("customer-profile-list")

        response = client.post(url, profile_data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_get_profile_success(self, api_client, customer_user, customer_profile):
        client = api_client(customer_user)
        url = reverse("customer-profile-me")

        response = client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["first_name"] == customer_profile.first_name
        assert response.data["last_name"] == customer_profile.last_name
        assert response.data["phone_number"] == customer_profile.phone_number

    def test_get_profile_unauthenticated(self, api_client):
        client = api_client()
        url = reverse("customer-profile-me")

        response = client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestCustomerOfferViewSet:

    def test_create_offer_success(self, api_client, customer_user, car_model, offer_data):
        client = api_client(customer_user)
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id, "max_price": offer_data["max_price"]}
        response = client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert Decimal(response.data["max_price"]) == Decimal(offer_data["max_price"])
        assert Offer.objects.filter(customer__user=customer_user).exists()

    def test_create_offer_unauthenticated(self, api_client, car_model, offer_data):
        client = api_client()
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id, "max_price": offer_data["max_price"]}
        response = client.post(url, data, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_offer_not_customer(self, api_client, user, car_model, offer_data):
        client = api_client(user)
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id, "max_price": offer_data["max_price"]}
        response = client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_create_offer_validation_error(self, api_client, customer_user, car_model):
        client = api_client(customer_user)
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id}
        response = client.post(url, data, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "max_price" in response.data

    def test_list_offers_success(self, api_client, customer_user, customer_offer):
        client = api_client(customer_user)
        url = reverse("customer-offer-list")

        response = client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["id"] == customer_offer.id
        assert response.data[0]["car_model"] == customer_offer.car_model.id
        assert Decimal(response.data[0]["max_price"]) == customer_offer.max_price
        assert response.data[0]["customer"]["first_name"] == customer_user.customer_profile.first_name

    def test_list_offers_empty(self, api_client, customer_user):
        client = api_client(customer_user)
        url = reverse("customer-offer-list")

        response = client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 0

    def test_list_offers_not_customer(self, api_client, user):
        client = api_client(user)
        url = reverse("customer-offer-list")

        response = client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN