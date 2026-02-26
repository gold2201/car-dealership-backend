import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from faker import Faker
from decimal import Decimal

from src.apps.customers.models import CustomerProfile, Offer
from src.apps.catalog.models import CarModel, CarBrand
from src.apps.users.models import UserRole

fake = Faker()
User = get_user_model()


@pytest.fixture
def api_client():
    def _api_client(user=None):
        client = APIClient()
        if user:
            client.force_authenticate(user=user)
        return client
    return _api_client


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email=fake.email(),
        password="strong_password"
    )


@pytest.fixture
def customer_user(db):
    user = User.objects.create_user(
        email=fake.email(),
        password="strong_password"
    )
    user.role = UserRole.CUSTOMER
    user.save(update_fields=["role"])

    phone = fake.phone_number()[:20]

    profile = CustomerProfile(
        user=user,
        first_name=fake.first_name(),
        last_name=fake.last_name(),
        phone_number=phone
    )
    profile.save()
    return user


@pytest.fixture
def customer_profile(customer_user):
    return customer_user.customer_profile


@pytest.fixture
def profile_data():
    return {
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "phone_number": fake.phone_number()[:20]
    }


@pytest.fixture
def brand(db):
    return CarBrand.objects.create(name=fake.company()[:50])


@pytest.fixture
def car_model(db, brand):
    year_str = str(fake.year())
    year_date = f"{year_str}-01-01"

    return CarModel.objects.create(
        name=fake.word().upper()[:50],
        brand=brand,
        year=year_date,
        engine_type=fake.random_element(elements=("Petrol", "Diesel", "Electric", "Hybrid")),
        horse_power=fake.random_int(min=50, max=500),
        body_type=fake.random_element(elements=("Sedan", "SUV", "Hatchback", "Coupe"))
    )


@pytest.fixture
def offer_data():
    price = Decimal(fake.random_number(digits=5)) / Decimal('100')
    return {"max_price": price}


@pytest.fixture
def customer_offer(customer_profile, car_model, offer_data):
    offer = Offer(
        customer=customer_profile,
        car_model=car_model,
        max_price=Decimal(str(offer_data["max_price"]))
    )
    offer.save()
    return offer