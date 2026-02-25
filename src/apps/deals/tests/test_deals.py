from datetime import date
from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from src.apps.catalog.models import CarModel, CarBrand, EngineType, BodyType
from src.apps.customers.models import CustomerProfile
from src.apps.dealerships.models import DealershipProfile, DealershipCarStock
from src.apps.deals.models import SupplierDeal, CustomerDeal
from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile
from src.apps.users.models import UserRole, User


class DealershipSupplierDealTest(APITestCase):
    def setUp(self):
        self.client = APIClient()

        self.dealer = User.objects.create_user(
            email="dealer@test.com",
            password="123",
            role=UserRole.DEALERSHIP
        )

        self.supplier = User.objects.create_user(
            email="supplier@test.com",
            password="123",
            role=UserRole.SUPPLIER
        )

        self.supplier_profile = SupplierProfile.objects.create(
            user=self.supplier,
            name="Supplier",
            founded_year=2020,
            country="US",
        )

        self.dealership_profile = DealershipProfile.objects.create(
            user=self.dealer,
            name="Dealer",
            location="US",
            balance=Decimal("1000000.00"),
        )

        self.brand = CarBrand.objects.create(name="Tesla")

        self.car_model = CarModel.objects.create(
            name="Model S",
            brand=self.brand,
            year=date(2023, 1, 1),
            horse_power=1000,
            engine_type=EngineType.ELECTRIC,
            body_type=BodyType.SEDAN
        )

        self.supplier_car_offer = SupplierCarOffer.objects.create(
            supplier=self.supplier_profile,
            car_model=self.car_model,
            price=1000,
            quantity_available=10
        )

        self.supplier_deal = SupplierDeal.objects.create(
            supplier=self.supplier_profile,
            dealership=self.dealership_profile,
            car_model=self.car_model,
            quantity=2,
            price_per_unit=1000,
            deal_date=date.today()
        )

    def test_dealership_supplier_get_unauthenticated(self):
        url = reverse('dealership-supplier-deal-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_dealership_supplier_get_authenticated(self):
        self.client.force_authenticate(user=self.dealer)
        url = reverse('dealership-supplier-deal-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_dealership_supplier_retrieve_unauthenticated(self):
        url = reverse(
            "dealership-supplier-deal-detail",
            args=[self.supplier_deal.id]
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_dealership_supplier_retrieve_authenticated(self):
        self.client.force_authenticate(user=self.dealer)

        url = reverse(
            "dealership-supplier-deal-detail",
            args=[self.supplier_deal.id]
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.supplier_deal.id)

    def test_supplier_can_view_deal(self):
        self.client.force_authenticate(user=self.supplier)

        url = reverse(
            "dealership-supplier-deal-detail",
            args=[self.supplier_deal.id]
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_dealership_supplier_create(self):
        self.client.force_authenticate(user=self.dealer)

        url = reverse("dealership-supplier-deal-list")

        payload = {
            "supplier": self.supplier_profile.id,
            "dealership": self.dealership_profile.id,
            "car_model": self.car_model.id,
            "quantity": 5,
            "price_per_unit": 1000,
            "deal_date": str(date.today())
        }

        response = self.client.post(url, payload)

        print(response.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_supplier_deal_invalid_quantity(self):
        self.client.force_authenticate(user=self.dealer)

        url = reverse("dealership-supplier-deal-list")

        payload = {
            "supplier": self.supplier_profile.id,
            "car_model": self.car_model.id,
            "quantity": 0,
            "price_per_unit": 1000,
            "deal_date": str(date.today())
        }

        response = self.client.post(url, payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class CustomerDealershipDealTest(APITestCase):
    def setUp(self):
        self.client = APIClient()

        self.dealer = User.objects.create_user(
            email="dealer@test.com",
            password="123",
            role=UserRole.DEALERSHIP
        )

        self.customer = User.objects.create_user(
            email="customerr@test.com",
            password="123",
            role=UserRole.CUSTOMER
        )

        self.customer_profile = CustomerProfile.objects.create(
            user=self.customer,
            first_name="Bob",
            last_name="Bab",
            phone_number="+375333649792",
            balance=Decimal("1000000.00"),
        )

        self.dealership_profile = DealershipProfile.objects.create(
            user=self.dealer,
            name="Dealer",
            location="US"
        )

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
            dealership=self.dealership_profile,
            car_model=self.car_model,
            price=1000,
            quantity_available=10,
        )

        self.customer_deal = CustomerDeal.objects.create(
            dealership=self.dealership_profile,
            customer=self.customer_profile,
            car_model=self.car_model,
            quantity=2,
            price_per_unit=1000,
            deal_date=date.today(),
            stock_item=self.stock_item
        )

    def test_customer_dealership_get_unauthenticated(self):
        url = reverse('customer-dealership-deal-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_dealership_get_authenticated(self):
        self.client.force_authenticate(user=self.customer)
        url = reverse("customer-dealership-deal-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_customer_dealership_create(self):
        self.client.force_authenticate(user=self.customer)

        url = reverse("customer-dealership-deal-list")

        payload = {
            "customer": self.customer_profile.id,
            "dealership": self.dealership_profile.id,
            "car_model": self.car_model.id,
            "quantity": 5,
            "price_per_unit": 1000,
            "deal_date": str(date.today()),
            "stock_item": self.stock_item.id
        }

        response = self.client.post(url, payload)

        print(response.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)