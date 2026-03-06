import pytest
from django.urls import reverse

from src.apps.suppliers.models import SupplierProfile, SupplierCarOffer

pytestmark = pytest.mark.django_db


class TestSupplierProfileViewSet:

    def test_create_profile_success(self, api_client, user, profile_data):
        client = api_client(user)

        url = reverse("supplier-profile-list")

        response = client.post(url, profile_data, format="json")

        assert response.status_code == 201
        assert SupplierProfile.objects.filter(user=user).exists()

        profile = SupplierProfile.objects.get(user=user)

        assert profile.name == profile_data["name"]
        assert profile.founded_year == profile_data["founded_year"]


    def test_create_profile_unauthorized(self, api_client, profile_data):
        client = api_client()

        url = reverse("supplier-profile-list")

        response = client.post(url, profile_data, format="json")

        assert response.status_code == 401


    def test_get_me_profile(self, api_client, supplier_user):
        client = api_client(supplier_user)

        url = reverse("supplier-profile-me")

        response = client.get(url)

        assert response.status_code == 200
        assert response.data["name"] == supplier_user.supplier_profile.name


    def test_update_profile(self, api_client, supplier_user):
        client = api_client(supplier_user)

        url = reverse("supplier-profile-update-profile")

        data = {
            "name": "Updated Supplier",
            "founded_year": 2000,
            "country": "US",
        }

        response = client.put(url, data, format="json")

        assert response.status_code == 200
        assert response.data["name"] == "Updated Supplier"

        supplier_user.supplier_profile.refresh_from_db()

        assert supplier_user.supplier_profile.name == "Updated Supplier"


    def test_partial_update_profile(self, api_client, supplier_user):
        client = api_client(supplier_user)

        url = reverse("supplier-profile-partial-update-profile")

        response = client.patch(url, {"name": "Patched"}, format="json")

        assert response.status_code == 200

        supplier_user.supplier_profile.refresh_from_db()

        assert supplier_user.supplier_profile.name == "Patched"


    def test_delete_profile(self, api_client, supplier_user):
        client = api_client(supplier_user)

        url = reverse("supplier-profile-delete-profile")

        response = client.delete(url)

        assert response.status_code == 204
        assert not SupplierProfile.objects.filter(user=supplier_user).exists()

class TestSupplierCarOfferViewSet:

    def test_create_offer(self, api_client, supplier_user, offer_data):
        client = api_client(supplier_user)

        url = reverse("supplier-offer-list")

        response = client.post(url, offer_data, format="json")

        assert response.status_code == 201

        assert SupplierCarOffer.objects.filter(
            supplier=supplier_user.supplier_profile
        ).exists()

        assert response.data["price"] == offer_data["price"]


    def test_create_offer_unauthorized(self, api_client, offer_data):
        client = api_client()

        url = reverse("supplier-offer-list")

        response = client.post(url, offer_data, format="json")

        assert response.status_code == 401


    def test_list_supplier_offers(self, api_client, supplier_user, supplier_offer):
        client = api_client(supplier_user)

        url = reverse("supplier-offer-list")

        response = client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 1


    def test_supplier_sees_only_own_offers(
        self,
        api_client,
        supplier_user,
        supplier_offer,
        car_model,
    ):
        from django.contrib.auth import get_user_model
        from src.apps.users.models import UserRole
        from src.apps.suppliers.models import SupplierProfile

        User = get_user_model()

        other_user = User.objects.create(
            email="other@test.com",
            password="password",
            role=UserRole.SUPPLIER,
        )

        other_profile = SupplierProfile.objects.create(
            user=other_user,
            name="Other Supplier",
            country="US",
        )

        SupplierCarOffer.objects.create(
            supplier=other_profile,
            car_model=car_model,
            price="30000",
            quantity_available=3,
        )

        client = api_client(supplier_user)

        url = reverse("supplier-offer-list")

        response = client.get(url)

        assert response.status_code == 200
        assert len(response.data) == 1


    def test_delete_offer(self, api_client, supplier_user, supplier_offer):
        client = api_client(supplier_user)

        url = reverse(
            "supplier-offer-detail",
            args=[supplier_offer.id],
        )

        response = client.delete(url)

        assert response.status_code == 204

        assert not SupplierCarOffer.objects.filter(
            id=supplier_offer.id
        ).exists()