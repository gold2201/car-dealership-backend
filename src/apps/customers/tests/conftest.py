from datetime import date

import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from faker import Faker
from decimal import Decimal

from src.apps.customers.models import CustomerProfile, Offer
from src.apps.catalog.models import CarBrand, CarModel, EngineType, BodyType
from src.apps.users.models import UserRole

fake = Faker()
User = get_user_model()

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def auth_api_client(api_client):
    def _auth(user):
        api_client.force_authenticate(user=user)
        return api_client
    return _auth

@pytest.fixture
def user(db):
    user = User.objects.create_user(
        email=fake.email(),
        password="strong_password"
    )
    user.email_verified = True
    user.save(update_fields=["email_verified"])
    return user

@pytest.fixture
def customer_user(db):
    user_with_role = User.objects.create_user(
        email=fake.email(),
        password="strong_password"
    )
    user_with_role.email_verified = True
    user_with_role.role = UserRole.CUSTOMER
    user_with_role.save(update_fields=["role","email_verified"])

    return user_with_role

@pytest.fixture
def customer_profile(customer_user):
    phone = "+12345678987"

    profile = CustomerProfile(
        user=customer_user,
        first_name=fake.first_name(),
        last_name=fake.last_name(),
        phone_number=phone
    )
    profile.save()
    return profile

@pytest.fixture
def profile_data():
    return {
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "phone_number": "+12345678987"
    }


@pytest.fixture
def brand(db):
    return CarBrand.objects.create(name=fake.company()[:100])


@pytest.fixture
def car_model(db, brand):
    year = fake.year()
    year_date = date(int(year), 1, 1)

    return CarModel.objects.create(
        name=fake.word().upper()[:50],
        brand=brand,
        year=year_date,
        engine_type=EngineType.PETROL,
        horse_power=fake.random_int(min=50, max=500),
        body_type=BodyType.SEDAN,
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