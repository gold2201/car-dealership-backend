import pytest
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from rest_framework.test import APIClient

from src.apps.catalog.models import CarBrand, CarModel
from src.apps.promotions.models import Promotion
from src.apps.users.models import User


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
def supplier_user(db):
    return User.objects.create_user(email="supplier1@gmail.com", password="strong_password", role="SUPPLIER")


@pytest.fixture
def dealership_user(db):
    return User.objects.create_user(email="dealer1@gmail.com", password="strong_password", role="DEALERSHIP")


@pytest.fixture
def customer_user(db):
    return User.objects.create_user(email="customer1@gmail.com", password="strong_password", role="CUSTOMER")


@pytest.fixture
def car_brand(db):
    return CarBrand.objects.create(name="BMW")


@pytest.fixture
def car_model(db, car_brand):
    return CarModel.objects.create(
        brand=car_brand,
        name="M3",
        year="2023-01-01",
        engine_type="PETROL",
        horse_power=450,
        body_type="SEDAN"
    )


@pytest.fixture
def promotion(db, supplier_user, car_model):
    content_type = ContentType.objects.get_for_model(supplier_user)
    return Promotion.objects.create(
        owner_type=content_type,
        owner_id=supplier_user.id,
        promotion_type="SUPPLIER",
        name="Test Promo",
        description="Test description",
        discount_percent=10,
        start_date=timezone.now().date(),
        end_date=timezone.now().date() + timezone.timedelta(days=10),
        car_model=car_model
    )