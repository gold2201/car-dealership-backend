import pytest
from django.urls import reverse
from rest_framework import status
from decimal import Decimal

from src.apps.customers.models import CustomerProfile, Offer

pytestmark = pytest.mark.django_db


class TestCustomerProfileViewSet:

    def test_create_profile_success(self, auth_api_client, user, profile_data):
        client = auth_api_client(user)
        url = reverse("customer-profile-list")

        response = client.post(url, profile_data, format="json")

        print(response.data)

        assert response.status_code == status.HTTP_201_CREATED
        assert CustomerProfile.objects.filter(user=user).exists()
        assert response.data["first_name"] == profile_data["first_name"]
        assert response.data["last_name"] == profile_data["last_name"]
        assert response.data["phone_number"] == profile_data["phone_number"]

    def test_create_profile_unauthenticated(self, api_client, profile_data):
        url = reverse("customer-profile-list")

        response = api_client.post(url, profile_data, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_duplicate_profile(self, auth_api_client, customer_user, profile_data):
        client = auth_api_client(customer_user)
        url = reverse("customer-profile-list")

        client.post(url, profile_data, format="json")

        response = client.post(url, profile_data, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_get_profile_success(self, auth_api_client, customer_user, customer_profile):
        client = auth_api_client(customer_user)
        url = reverse("customer-profile-me")

        response = client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["first_name"] == customer_profile.first_name
        assert response.data["last_name"] == customer_profile.last_name
        assert response.data["phone_number"] == customer_profile.phone_number

    def test_get_profile_unauthenticated(self, api_client):
        url = reverse("customer-profile-me")

        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_customer_profile(self, auth_api_client, customer_user, customer_profile, profile_data):
        client = auth_api_client(customer_user)
        url = reverse("customer-profile-update-profile")

        response = client.put(url, profile_data, format="json")

        print(response.data)

        assert response.status_code == status.HTTP_200_OK
        assert response.status_code == status.HTTP_200_OK
        customer_profile.refresh_from_db()
        assert customer_profile.first_name == profile_data["first_name"]

    def test_partial_update_customer_profile(self, auth_api_client, customer_user, customer_profile):
        client = auth_api_client(customer_user)
        url = reverse("customer-profile-partial-update-profile")

        response = client.patch(url, {"first_name": "PatchName"}, format="json")
        assert response.status_code == status.HTTP_200_OK
        customer_profile.refresh_from_db()
        assert customer_profile.first_name == "PatchName"

    def test_delete_customer_profile(self, auth_api_client, customer_user, customer_profile):
        client = auth_api_client(customer_user)
        url = reverse("customer-profile-delete-profile")

        response = client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT

        profile_exists = CustomerProfile.objects.filter(user=customer_user).exists()
        assert profile_exists

        customer_profile.refresh_from_db()
        assert not customer_profile.is_active


class TestCustomerOfferViewSet:

    def test_create_offer_success(self, auth_api_client, customer_user, customer_profile, car_model, offer_data):
        client = auth_api_client(customer_user)
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id, "max_price": offer_data["max_price"]}
        response = client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert Decimal(response.data["max_price"]) == Decimal(offer_data["max_price"])
        assert Offer.objects.filter(customer=customer_profile).exists()

    def test_create_offer_unauthenticated(self, api_client, car_model, offer_data):
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id, "max_price": offer_data["max_price"]}
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_create_offer_not_customer(self, auth_api_client, user, car_model, offer_data):
        client = auth_api_client(user)
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id, "max_price": offer_data["max_price"]}
        response = client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_create_offer_validation_error(self, auth_api_client, customer_user, car_model):
        client = auth_api_client(customer_user)
        url = reverse("customer-offer-list")

        data = {"car_model": car_model.id}
        response = client.post(url, data, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "max_price" in response.data

    def test_list_offers_success(self, auth_api_client, customer_user,customer_profile, customer_offer):
        client = auth_api_client(customer_user)
        url = reverse("customer-offer-list")

        response = client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["id"] == customer_offer.id
        assert response.data[0]["car_model"] == customer_offer.car_model.id
        assert Decimal(response.data[0]["max_price"]) == customer_offer.max_price
        assert response.data[0]["customer"]["first_name"] == customer_profile.first_name

    def test_list_offers_empty(self, auth_api_client, customer_user):
        client = auth_api_client(customer_user)
        url = reverse("customer-offer-list")

        response = client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 0

    def test_list_offers_not_customer(self, auth_api_client, user):
        client = auth_api_client(user)
        url = reverse("customer-offer-list")

        response = client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_delete_customer_offer(self, auth_api_client, customer_user, customer_offer):
        client = auth_api_client(customer_user)
        url = reverse("customer-offer-detail", args=[customer_offer.id])

        response = client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT

        assert Offer.objects.filter(id=customer_offer.id).exists()

        customer_offer.refresh_from_db()
        assert not customer_offer.is_active
