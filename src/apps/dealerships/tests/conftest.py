import pytest

from src.apps.dealerships.tests.factories import DealershipFactory, CustomerFactory, SupplierFactory, CarModelFactory, \
    CustomerDealFactoryWithDate, DealershipCarStockFactory, SupplierOfferFactory, PromotionFactory, \
    DealershipPreferredCharacteristicFactory, SupplierDealFactory
from src.apps.deals.models import CustomerDeal


@pytest.fixture
def mock_create_purchase(mocker):
    return mocker.patch("src.apps.dealerships.services.purchase_service.create_purchase")


@pytest.fixture
def completed_deal_status():
    return CustomerDeal.Status.COMPLETED


@pytest.fixture
def dealership_factory():
    return DealershipFactory


@pytest.fixture
def customer_factory():
    return CustomerFactory


@pytest.fixture
def supplier_factory():
    return SupplierFactory


@pytest.fixture
def car_model_factory():
    return CarModelFactory


@pytest.fixture
def stock_factory():
    return DealershipCarStockFactory


@pytest.fixture
def supplier_offer_factory():
    return SupplierOfferFactory


@pytest.fixture
def customer_deal_factory():
    return CustomerDealFactoryWithDate

@pytest.fixture
def promotion_factory():
    return PromotionFactory


@pytest.fixture
def preferred_characteristic_factory():
    return DealershipPreferredCharacteristicFactory

@pytest.fixture
def supplier_deal_factory():
    return SupplierDealFactory