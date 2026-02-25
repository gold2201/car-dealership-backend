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

class BaseDealershipTestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()

        self.dealer = User.objects.create_user(
            email="dealer@test.com",
            password="123",
            role=UserRole.DEALERSHIP
        )
        self.profile = DealershipProfile.objects.create(
            user=self.dealer,
            name="Dealer",
            location="US"
        )

        self.other_dealer = User.objects.create_user(
            email="other@test.com",
            password="123",
            role=UserRole.DEALERSHIP
        )
        self.other_profile = DealershipProfile.objects.create(
            user=self.other_dealer,
            name="Other",
            location="US"
        )

class DealershipProfileViewSetTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.dealer_user = User.objects.create_user(
            email="dealer@test.com",
            password="password123",
            role=UserRole.DEALERSHIP
        )
        self.customer_user = User.objects.create_user(
            email="customer@test.com",
            password="password123",
            role=UserRole.CUSTOMER
        )
        self.dealer_with_profile = User.objects.create_user(
            email="dealer2@test.com",
            password="password123",
            role=UserRole.DEALERSHIP
        )
        self.profile = DealershipProfile.objects.create(
            user=self.dealer_with_profile,
            name="Test Dealership",
            location="US"
        )
        self.profile_data = {
            "name": "New Dealership",
            "location": "CA"
        }

    def test_create_profile_unauthenticated(self):
        url = reverse("dealership-profile-list")
        response = self.client.post(url, self.profile_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_profile_success(self):
        self.client.force_authenticate(user=self.dealer_user)
        url = reverse("dealership-profile-list")
        response = self.client.post(url, self.profile_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(DealershipProfile.objects.filter(user=self.dealer_user).exists())
        self.assertEqual(response.data["name"], self.profile_data["name"])
        self.assertEqual(response.data["location"], self.profile_data["location"])

    def test_create_duplicate_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        url = reverse("dealership-profile-list")
        response = self.client.post(url, self.profile_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_me_unauthenticated(self):
        url = reverse("dealership-profile-me")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_by_customer(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse("dealership-profile-me")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_me_without_profile(self):
        self.client.force_authenticate(user=self.dealer_user)
        url = reverse("dealership-profile-me")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_me_success(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        url = reverse("dealership-profile-me")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.profile.name)

    def test_update_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        url = reverse("dealership-profile-update-profile")
        update_data = {"name": "Updated Dealership", "location": "US"}
        response = self.client.put(url, update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.name, "Updated Dealership")
        self.assertEqual(self.profile.location, "US")

    def test_partial_update_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        url = reverse("dealership-profile-partial-update-profile")
        response = self.client.patch(url, {"name": "Patched"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.name, "Patched")

    def test_delete_profile(self):
        self.client.force_authenticate(user=self.dealer_with_profile)
        url = reverse("dealership-profile-delete-profile")
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(DealershipProfile.objects.filter(user=self.dealer_with_profile).exists())
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.is_active)

class DealershipCarStockViewSetTests(BaseDealershipTestCase):
    def setUp(self):
        super().setUp()

        self.brand = CarBrand.objects.create(name="Tesla")

        self.car_model = CarModel.objects.create(
            name="Model S",
            brand=self.brand,
            year=date(2023, 1, 1),
            horse_power=1000,
            engine_type=EngineType.ELECTRIC,
            body_type=BodyType.SEDAN
        )

        self.stock_item = DealershipCarStock.objects.create(
            dealership=self.profile,
            car_model=self.car_model,
            quantity=5
        )

        self.other_stock_item = DealershipCarStock.objects.create(
            dealership=self.other_profile,
            car_model=self.car_model,
            quantity=3
        )

        self.valid_data = {
            "car_model": self.car_model.id,
            "quantity": 10
        }

    def test_list_unauthenticated(self):
        url = reverse("dealership-car-stock-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_by_customer(self):
        customer = User.objects.create_user(email="cust@test.com", password="123", role=UserRole.CUSTOMER)
        self.client.force_authenticate(user=customer)
        url = reverse("dealership-car-stock-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_returns_only_own_stock(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-car-stock-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.stock_item.id)

    def test_create_stock(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-car-stock-list")
        response = self.client.post(url, self.valid_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DealershipCarStock.objects.filter(dealership=self.profile).count(), 2)
        self.assertEqual(response.data["quantity"], 10)

    def test_create_stock_without_profile(self):
        dealer_no_profile = User.objects.create_user(email="no@test.com", password="123", role=UserRole.DEALERSHIP)
        self.client.force_authenticate(user=dealer_no_profile)
        url = reverse("dealership-car-stock-list")
        response = self.client.post(url, self.valid_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_stock(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-car-stock-detail", args=[self.stock_item.id])
        update_data = {"car_model": self.car_model.id, "quantity": 7}
        response = self.client.put(url, update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.stock_item.refresh_from_db()
        self.assertEqual(self.stock_item.quantity, 7)

    def test_delete_stock(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-car-stock-detail", args=[self.stock_item.id])
        response = self.client.delete(url)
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

    def test_list_own_preferences(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-preferences-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.pref.id)

    def test_create_preference(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-preferences-list")
        response = self.client.post(url, self.valid_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DealershipPreferredCharacteristic.objects.filter(dealership=self.profile).count(), 2)

    def test_update_preference(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-preferences-detail", args=[self.pref.id])
        update_data = {"engine_type": EngineType.DIESEL, "body_type": BodyType.HATCHBACK, "preferences": {}}
        response = self.client.put(url, update_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.pref.refresh_from_db()
        self.assertEqual(self.pref.engine_type, EngineType.DIESEL)

    def test_delete_preference(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-preferences-detail", args=[self.pref.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertTrue(DealershipPreferredCharacteristic.objects.filter(id=self.pref.id).exists())
        self.pref.refresh_from_db()
        self.assertFalse(self.pref.is_active)

class DealershipBestOfferViewSetTests(BaseDealershipTestCase):
    def setUp(self):
        super().setUp()

        self.brand = CarBrand.objects.create(name="Tesla")

        self.supplier = SupplierProfile.objects.create(
            user=User.objects.create_user(
                email="supp@test.com",
                password="123",
                role=UserRole.SUPPLIER
            ),
            name="Supplier"
        )

        self.car_model = CarModel.objects.create(
            name="Model Y",
            brand=self.brand,
            year="2023-01-01",
            horse_power=1000,
            engine_type=EngineType.ELECTRIC,
            body_type=BodyType.SUV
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

    def test_list_only_own_offers(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-best-offer-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.offer.id)

    def test_retrieve_own_offer(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-best-offer-detail", args=[self.offer.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["price"], "50000.00")

    def test_retrieve_other_offer_not_found(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-best-offer-detail", args=[self.other_offer.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

class DealershipCustomerStatViewSetTests(BaseDealershipTestCase):
    def setUp(self):
        super().setUp()
        self.customer_user = User.objects.create_user(
            email="cust@test.com",
            password="123",
            role=UserRole.CUSTOMER
        )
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

    def test_list_only_own_stats(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-customer-stat-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.stat.id)

    def test_retrieve_own_stat(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-customer-stat-detail", args=[self.stat.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["purchases_count"], 3)

    def test_retrieve_other_stat_not_found(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse("dealership-customer-stat-detail", args=[self.other_stat.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)