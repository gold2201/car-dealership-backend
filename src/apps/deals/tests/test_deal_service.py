from datetime import date

from django.test import TestCase
from rest_framework.exceptions import ValidationError

from src.apps.dealerships.tests.test_dealership import create_user, create_car_model
from src.apps.deals.models import SupplierDeal, CustomerDeal
from src.apps.deals.services.deal_service import deal_service
from src.apps.suppliers.models import SupplierProfile, SupplierCarOffer
from src.apps.dealerships.models import DealershipProfile, DealershipCarStock
from src.apps.customers.models import CustomerProfile
from src.apps.users.models import UserRole

class DealServiceTests(TestCase):

    def setUp(self):
        self.dealer_user = create_user("dealer@test.com", UserRole.DEALERSHIP)
        self.supplier_user = create_user("supplier@test.com", UserRole.SUPPLIER)
        self.customer_user = create_user("customer@test.com", UserRole.CUSTOMER)

        self.dealer = DealershipProfile.objects.create(
            user=self.dealer_user,
            name="Dealer",
            location="US",
            balance=100000
        )

        self.supplier = SupplierProfile.objects.create(
            user=self.supplier_user,
            name="Supplier",
            balance=0
        )

        self.customer = CustomerProfile.objects.create(
            user=self.customer_user,
            first_name="John",
            last_name="Doe",
            phone_number="123",
            balance=50000
        )

        self.car = create_car_model()

        self.supplier_offer = SupplierCarOffer.objects.create(
            supplier=self.supplier,
            car_model=self.car,
            quantity_available=10,
            price=1000
        )

        self.dealer_stock = DealershipCarStock.objects.create(
            dealership=self.dealer,
            car_model=self.car,
            quantity_available=5,
            price=2000
        )

    def test_supplier_deal_success(self):
        data = {
            "car_model": self.car,
            "quantity": 2,
            "deal_date": date.today(),
        }

        deal = deal_service(
            deal_class=SupplierDeal,
            source_entity=self.dealer,
            target_entity=self.supplier,
            validated_data=data
        )

        self.dealer.refresh_from_db()
        self.supplier.refresh_from_db()
        self.supplier_offer.refresh_from_db()

        self.assertEqual(deal.quantity, 2)
        self.assertEqual(self.dealer.balance, 100000 - 2000)
        self.assertEqual(self.supplier.balance, 2000)
        self.assertEqual(self.supplier_offer.quantity_available, 8)

    def test_supplier_deal_insufficient_balance(self):
        self.dealer.balance = 500
        self.dealer.save()

        data = {
            "car_model": self.car,
            "quantity": 2,
            "deal_date": date.today(),
        }

        with self.assertRaises(ValidationError):
            deal_service(
                deal_class=SupplierDeal,
                source_entity=self.dealer,
                target_entity=self.supplier,
                validated_data=data
            )

    def test_supplier_deal_not_enough_stock(self):
        data = {
            "car_model": self.car,
            "quantity": 20,
            "deal_date": date.today(),
        }

        with self.assertRaises(ValidationError):
            deal_service(
                deal_class=SupplierDeal,
                source_entity=self.dealer,
                target_entity=self.supplier,
                validated_data=data
            )

    def test_supplier_deal_no_offer(self):
        self.supplier_offer.delete()

        data = {
            "car_model": self.car,
            "quantity": 1,
            "deal_date": date.today(),
        }

        with self.assertRaises(ValidationError):
            deal_service(
                deal_class=SupplierDeal,
                source_entity=self.dealer,
                target_entity=self.supplier,
                validated_data=data
            )

    def test_customer_deal_success(self):
        data = {
            "car_model": self.car,
            "quantity": 1,
            "deal_date": date.today(),
        }

        deal = deal_service(
            deal_class=CustomerDeal,
            source_entity=self.customer,
            target_entity=self.dealer,
            validated_data=data
        )

        self.customer.refresh_from_db()
        self.dealer.refresh_from_db()
        self.dealer_stock.refresh_from_db()

        self.assertEqual(self.customer.balance, 50000 - 2000)
        self.assertEqual(self.dealer.balance, 100000 + 2000)
        self.assertEqual(self.dealer_stock.quantity_available, 4)