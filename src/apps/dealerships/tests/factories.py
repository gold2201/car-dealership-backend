from datetime import date, timedelta

import factory

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

from src.apps.catalog.models import CarModel, CarBrand, BodyType, EngineType
from src.apps.customers.models import CustomerProfile
from src.apps.dealerships.models import DealershipProfile, DealershipCarStock, DealershipPreferredCharacteristic
from src.apps.deals.models import CustomerDeal, SupplierDeal
from src.apps.promotions.models import Promotion
from src.apps.suppliers.models import SupplierProfile, SupplierCarOffer
from src.apps.users.models import UserRole

User  = get_user_model()

class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@test.com")
    role = UserRole.CUSTOMER

    is_active = True
    is_staff = False
    email_verified = True

    class Params:
        admin = factory.Trait(
            role=UserRole.ADMIN,
            is_staff=True
        )

        customer = factory.Trait(
            role=UserRole.CUSTOMER
        )

        supplier = factory.Trait(
            role=UserRole.SUPPLIER
        )

        dealership = factory.Trait(
            role=UserRole.DEALERSHIP
        )

class CarBrandFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CarBrand

    name = factory.Sequence(lambda n: f"Brand {n}")

class CarModelFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CarModel

    brand = factory.SubFactory(CarBrandFactory)

    name = factory.Sequence(lambda n: f"Model {n}")

    year = factory.LazyFunction(lambda: date(2020, 1, 1))

    engine_type = EngineType.PETROL
    body_type = BodyType.SEDAN

    horse_power = 150

class CustomerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CustomerProfile

    user = factory.SubFactory(UserFactory, customer=True)
    balance = 100000
    first_name = factory.Sequence(lambda n: f"First Name {n}")
    last_name = factory.Sequence(lambda n: f"Last Name {n}")
    phone_number = "+375333649792"

class DealershipFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = DealershipProfile

    user = factory.SubFactory(UserFactory, dealership=True)
    name = factory.Sequence(lambda n: f"Dealer Name {n}")
    location = "US"
    balance = 100000

class SupplierFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SupplierProfile

    user = factory.SubFactory(UserFactory, supplier=True)
    name = factory.Sequence(lambda n: f"Sup Name {n}")
    founded_year = 2005
    country = "US"
    balance = 100000


class CustomerDealFactoryWithDate(factory.django.DjangoModelFactory):
    class Meta:
        model = CustomerDeal

    dealership = factory.SubFactory(DealershipFactory)
    customer = factory.SubFactory(CustomerFactory)
    car_model = factory.SubFactory(CarModelFactory)
    quantity = 1
    price_per_unit = 20000
    status = CustomerDeal.Status.COMPLETED
    deal_date = factory.LazyFunction(lambda: timezone.now().date() - timedelta(days=1))
    stock_item = None

class DealershipCarStockFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = DealershipCarStock

    dealership = factory.SubFactory(DealershipFactory)
    car_model = factory.SubFactory(CarModelFactory)
    quantity_available = 10
    price = 20000

class SupplierOfferFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SupplierCarOffer

    supplier = factory.SubFactory(SupplierFactory)
    car_model = factory.SubFactory(CarModelFactory)
    quantity_available = 100
    price = 15000

class DealershipPreferredCharacteristicFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = DealershipPreferredCharacteristic

    dealership = factory.SubFactory(DealershipFactory)
    engine_type = EngineType.PETROL
    body_type = BodyType.SEDAN
    preferences: dict = {}

class PromotionFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Promotion

    owner = factory.SubFactory(SupplierFactory)
    owner_type = factory.LazyFunction(
        lambda: ContentType.objects.get_for_model(SupplierProfile)
    )

    promotion_type = Promotion.PromotionType.SUPPLIER

    name = factory.Sequence(lambda n: f"Promo {n}")
    description = "Test"
    discount_percent = 10

    start_date = factory.LazyFunction(lambda: timezone.now().date() - timedelta(days=1))
    end_date = factory.LazyFunction(lambda: timezone.now().date() + timedelta(days=1))

    car_model = None
    car_brand = None

class SupplierDealFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SupplierDeal

    supplier = factory.SubFactory(SupplierFactory)
    dealership = factory.SubFactory(DealershipFactory)
    car_model = factory.SubFactory(CarModelFactory)
    quantity = 1
    price_per_unit = 25000
    total_amount = factory.LazyAttribute(lambda obj: obj.quantity * obj.price_per_unit)
    status = SupplierDeal.Status.COMPLETED
    deal_date = factory.LazyFunction(lambda: timezone.now().date() - timedelta(days=1))