from datetime import date

import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from faker import Faker

from src.apps.catalog.models import CarBrand, CarModel
from src.apps.suppliers.models import SupplierProfile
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
    return User.objects.create(
        email=fake.email(),
        password="strong_password",
    )

@pytest.fixture
def supplier_user(db):
    user = User.objects.create(
        email=fake.email(),
        password="strong_password",
    )
    user.role = UserRole.SUPPLIER
    user.save(update_fields=["role"])

    return user

@pytest.fixture
def supplier_profile(supplier_user):
    profile = SupplierProfile(
        user=supplier_user,
        name=fake.name(),
        founded_year=int(fake.year()),
        country="US",
    )
    profile.save()
    return profile

@pytest.fixture
def profile_data(db):
    return {
        "name": fake.name(),
        "founded_year": int(fake.year()),
        "country": "US",
    }

@pytest.fixture
def brand(db):
    return CarBrand.objects.create(name=fake.company()[:50])


@pytest.fixture
def car_model(db, brand):
    year = fake.year()
    year_date = date(int(year), 1, 1)

    return CarModel.objects.create(
        name=fake.word().upper()[:50],
        brand=brand,
        year=year_date,
        engine_type="Electric",
        horse_power=fake.random_int(min=50, max=500),
        body_type="SUV"
    )

@pytest.fixture
def offer_data(car_model):
    return {
        "car_model": car_model.id,
        "price": "25000.00",
        "quantity_available": 10,
    }

@pytest.fixture
def supplier_offer(supplier_profile, car_model):
    from src.apps.suppliers.models import SupplierCarOffer

    return SupplierCarOffer.objects.create(
        supplier=supplier_profile,
        car_model=car_model,
        price="20000.00",
        quantity_available=5
    )
