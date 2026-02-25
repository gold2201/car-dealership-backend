from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from src.apps.catalog.models import CarModel, EngineType, BodyType, CarBrand
from src.apps.customers.models import CustomerProfile
from src.apps.dealerships.models import DealershipProfile, DealershipCarStock, DealershipPreferredCharacteristic, \
    DealershipBestOffer, DealershipCustomerStat
from src.apps.suppliers.models import SupplierProfile
from src.apps.users.models import UserRole

User = get_user_model()

def create_user(email, role, password="123"):
    return User.objects.create_user(
        email=email,
        password=password,
        email_verified=True,
        role=role
    )


def create_dealer_profile(user, name="Dealer", location="US"):
    return DealershipProfile.objects.create(
        user=user,
        name=name,
        location=location
    )


def create_car_model(brand_name="Tesla", model_name="Model S", **kwargs):
    brand, _ = CarBrand.objects.get_or_create(name=brand_name)
    defaults = {
        "name": model_name,
        "brand": brand,
        "year": date(2023, 1, 1),
        "horse_power": 1000,
        "engine_type": EngineType.ELECTRIC,
        "body_type": BodyType.SEDAN
    }
    defaults.update(kwargs)
    return CarModel.objects.create(**defaults)

class BaseDealershipTestCase(APITestCase):

    def setUp(self):
        self.client = APIClient()

        self.dealer = create_user("dealer@test.com", UserRole.DEALERSHIP)
        self.profile = create_dealer_profile(self.dealer, "Dealer", "US")

        self.other_dealer = create_user("other@test.com", UserRole.DEALERSHIP)
        self.other_profile = create_dealer_profile(self.other_dealer, "Other", "US")

class DealershipProfileViewSetTests(APITestCase):

    def setUp(self):
        self.client = APIClient()

        self.dealer_user = create_user("dealer@test.com", UserRole.DEALERSHIP, "password123")
        self.customer_user = create_user("customer@test.com", UserRole.CUSTOMER, "password123")
        self.dealer_with_profile = create_user("dealer2@test.com", UserRole.DEALERSHIP, "password123")

        self.profile = create_dealer_profile(self.dealer_with_profile, "Test Dealership", "US")

        self.profile_data = {"name": "New Dealership", "location": "CA"}

        self.list_url = reverse("dealership-profile-list")
        self.me_url = reverse("dealership-profile-me")
        self.update_url = reverse("dealership-profile-update-profile")
        self.partial_url = reverse("dealership-profile-partial-update-profile")
        self.delete_url = reverse("dealership-profile-delete-profile")

    def test_create_profile_unauthenticated(self):
        response = self.client.post(self.list_url, self.profile_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_profile_success(self):
        self.client.force_authenticate(user=self.dealer_user)
        response = self.client.post(self.list_url, self.profile_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(DealershipProfile.objects.filter(user=self.dealer_user).exists())
        self.assertEqual(response.data["name"], self.profile_data["name"])
        self.assertEqual(response.data["location"], self.profile_data["location"])

    def test_create_duplicate_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        response = self.client.post(self.list_url, self.profile_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_me_unauthenticated(self):
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_by_customer(self):
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_me_without_profile(self):
        self.client.force_authenticate(user=self.dealer_user)
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_me_success(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.profile.name)

    def test_update_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        update_data = {"name": "Updated Dealership", "location": "US"}
        response = self.client.put(self.update_url, update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.name, "Updated Dealership")
        self.assertEqual(self.profile.location, "US")

    def test_partial_update_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        response = self.client.patch(self.partial_url, {"name": "Patched"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.name, "Patched")

    def test_delete_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        response = self.client.delete(self.delete_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(DealershipProfile.objects.filter(user=self.dealer_with_profile).exists())
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.is_active)


class DealershipCarStockViewSetTests(BaseDealershipTestCase):

    def setUp(self):
        super().setUp()

        self.car_model = create_car_model()
        self.stock_item = DealershipCarStock.objects.create(
            dealership=self.profile,
            car_model=self.car_model,
            quantity_available=5,
            price=50000
        )
        self.other_stock_item = DealershipCarStock.objects.create(
            dealership=self.other_profile,
            car_model=self.car_model,
            quantity_available=3,
            price=50000
        )

        self.valid_data = {
            "car_model": self.car_model.id,
            "quantity_available": 10,
            "price":50000
        }

        self.list_url = reverse("dealership-car-stock-list")
        self.detail_url = lambda pk: reverse("dealership-car-stock-detail", args=[pk])

    def test_list_unauthenticated(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_by_customer(self):
        customer = create_user("cust@test.com", UserRole.CUSTOMER)
        self.client.force_authenticate(user=customer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_returns_only_own_stock(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.stock_item.id)

    def test_create_stock(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.post(self.list_url, self.valid_data, format="json")
        print(self.valid_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DealershipCarStock.objects.filter(dealership=self.profile).count(), 2)
        self.assertEqual(response.data["quantity_available"], 10)

    def test_create_stock_without_profile(self):
        dealer_no_profile = create_user("no@test.com", UserRole.DEALERSHIP)
        self.client.force_authenticate(user=dealer_no_profile)
        response = self.client.post(self.list_url, self.valid_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_stock(self):
        self.client.force_authenticate(user=self.dealer)
        update_data = {"car_model": self.car_model.id, "quantity_available": 7, "price": 50000}
        response = self.client.put(self.detail_url(self.stock_item.id), update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.stock_item.refresh_from_db()
        self.assertEqual(self.stock_item.quantity_available, 7)

    def test_delete_stock(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.delete(self.detail_url(self.stock_item.id))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(DealershipCarStock.objects.filter(id=self.stock_item.id).exists())
        self.stock_item.refresh_from_db()
        self.assertFalse(self.stock_item.is_active)


class DealershipPreferredCharacteristicViewSetTests(BaseDealershipTestCase):

    def setUp(self):
        super().setUp()

        self.pref = DealershipPreferredCharacteristic.objects.create(
            dealership=self.profile,
            engine_type=EngineType.ELECTRIC,
            body_type=BodyType.SEDAN,
            preferences={"color": "red"}
        )
        self.other_pref = DealershipPreferredCharacteristic.objects.create(
            dealership=self.other_profile,
            engine_type=EngineType.PETROL,
            body_type=BodyType.SUV
        )

        self.valid_data = {
            "engine_type": EngineType.HYBRID,
            "body_type": BodyType.COUPE,
            "preferences": {"year": 2023}
        }

        self.list_url = reverse("dealership-preferences-list")
        self.detail_url = lambda pk: reverse("dealership-preferences-detail", args=[pk])

    def test_list_own_preferences(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.pref.id)

    def test_create_preference(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.post(self.list_url, self.valid_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DealershipPreferredCharacteristic.objects.filter(dealership=self.profile).count(), 2)

    def test_update_preference(self):
        self.client.force_authenticate(user=self.dealer)
        update_data = {"engine_type": EngineType.DIESEL, "body_type": BodyType.HATCHBACK, "preferences": {}}
        response = self.client.put(self.detail_url(self.pref.id), update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.pref.refresh_from_db()
        self.assertEqual(self.pref.engine_type, EngineType.DIESEL)

    def test_delete_preference(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.delete(self.detail_url(self.pref.id))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(DealershipPreferredCharacteristic.objects.filter(id=self.pref.id).exists())
        self.pref.refresh_from_db()
        self.assertFalse(self.pref.is_active)


class DealershipBestOfferViewSetTests(BaseDealershipTestCase):

    def setUp(self):
        super().setUp()

        self.car_model = create_car_model(model_name="Model Y", body_type=BodyType.SUV)

        self.supplier = SupplierProfile.objects.create(
            user=create_user("supp@test.com", UserRole.SUPPLIER),
            name="Supplier"
        )

        self.offer = DealershipBestOffer.objects.create(
            dealership=self.profile,
            car_model=self.car_model,
            supplier=self.supplier,
            price=50000
        )
        self.other_offer = DealershipBestOffer.objects.create(
            dealership=self.other_profile,
            car_model=self.car_model,
            supplier=self.supplier,
            price=55000
        )

        self.list_url = reverse("dealership-best-offer-list")
        self.detail_url = lambda pk: reverse("dealership-best-offer-detail", args=[pk])

    def test_list_only_own_offers(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.offer.id)

    def test_retrieve_own_offer(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.detail_url(self.offer.id))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["price"], "50000.00")

    def test_retrieve_other_offer_not_found(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.detail_url(self.other_offer.id))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class DealershipCustomerStatViewSetTests(BaseDealershipTestCase):

    def setUp(self):
        super().setUp()

        self.customer_user = create_user("cust@test.com", UserRole.CUSTOMER)
        self.customer = CustomerProfile.objects.create(
            user=self.customer_user,
            first_name="John",
            last_name="Doe",
            phone_number="123456789"
        )

        self.stat = DealershipCustomerStat.objects.create(
            dealership=self.profile,
            customer=self.customer,
            purchases_count=3,
            total_spent=150000,
            last_purchase_date="2025-01-01T00:00:00Z"
        )
        self.other_stat = DealershipCustomerStat.objects.create(
            dealership=self.other_profile,
            customer=self.customer,
            purchases_count=1,
            total_spent=50000
        )

        self.list_url = reverse("dealership-customer-stat-list")
        self.detail_url = lambda pk: reverse("dealership-customer-stat-detail", args=[pk])

    def test_list_only_own_stats(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.stat.id)

    def test_retrieve_own_stat(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.detail_url(self.stat.id))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["purchases_count"], 3)

    def test_retrieve_other_stat_not_found(self):
        self.client.force_authenticate(user=self.dealer)
        response = self.client.get(self.detail_url(self.other_stat.id))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)