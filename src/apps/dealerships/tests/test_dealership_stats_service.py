import pytest
from decimal import Decimal

from django.utils import timezone

from src.apps.dealerships.services.dealership_stat_service import dealership_stats_service
from src.apps.dealerships.models import DealershipStats
from src.apps.deals.models import CustomerDeal, SupplierDeal

pytestmark = pytest.mark.django_db


class TestDealershipStatService:

    def test_get_or_create_creates_new_stats(self, dealership_factory):
        dealership = dealership_factory()

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats is not None
        assert stats.dealership == dealership
        assert stats.total_revenue == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.total_spent_on_suppliers == Decimal("0.00")
        assert stats.total_cars_bought_from_suppliers == 0
        assert stats.net_profit == Decimal("0.00")

    def test_get_or_create_returns_existing_stats(self, dealership_factory):
        dealership = dealership_factory()

        stats1 = dealership_stats_service.get_or_create_dealership_stats(dealership)
        stats2 = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats1.id == stats2.id
        assert DealershipStats.objects.filter(dealership=dealership).count() == 1

    def test_update_stats_with_customer_deals(self, dealership_factory, customer_deal_factory):
        dealership = dealership_factory()

        customer_deal_factory(dealership=dealership, quantity=2, price_per_unit=Decimal("35000.00"))
        customer_deal_factory(dealership=dealership, quantity=1, price_per_unit=Decimal("45000.00"))

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.total_revenue == Decimal("115000.00")
        assert stats.total_cars_sold == 3
        assert stats.total_spent_on_suppliers == Decimal("0.00")
        assert stats.total_cars_bought_from_suppliers == 0
        assert stats.net_profit == Decimal("115000.00")

    def test_update_stats_with_supplier_deals(self, dealership_factory, supplier_factory, car_model_factory):
        dealership = dealership_factory()
        supplier = supplier_factory()
        car_model = car_model_factory()

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=5,
            price_per_unit=Decimal("25000.00"),
            total_amount=Decimal("125000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=3,
            price_per_unit=Decimal("30000.00"),
            total_amount=Decimal("90000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.total_revenue == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.total_spent_on_suppliers == Decimal("215000.00")
        assert stats.total_cars_bought_from_suppliers == 8
        assert stats.net_profit == Decimal("-215000.00")

    def test_update_stats_with_both_deals(self, dealership_factory, customer_deal_factory, supplier_factory,
                                          car_model_factory):
        dealership = dealership_factory()
        supplier = supplier_factory()
        car_model = car_model_factory()

        customer_deal_factory(dealership=dealership, quantity=2, price_per_unit=Decimal("50000.00"))
        customer_deal_factory(dealership=dealership, quantity=1, price_per_unit=Decimal("60000.00"))

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=4,
            price_per_unit=Decimal("35000.00"),
            total_amount=Decimal("140000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.total_revenue == Decimal("160000.00")
        assert stats.total_cars_sold == 3
        assert stats.total_spent_on_suppliers == Decimal("140000.00")
        assert stats.total_cars_bought_from_suppliers == 4
        assert stats.net_profit == Decimal("20000.00")

    def test_update_stats_ignores_pending_customer_deals(self, dealership_factory, customer_deal_factory):
        dealership = dealership_factory()

        completed_deal = customer_deal_factory(
            dealership=dealership,
            quantity=2,
            price_per_unit=Decimal("35000.00")
        )

        CustomerDeal.objects.create(
            dealership=dealership,
            customer=completed_deal.customer,
            car_model=completed_deal.car_model,
            quantity=10,
            price_per_unit=Decimal("100000.00"),
            total_amount=Decimal("1000000.00"),
            status=CustomerDeal.Status.PENDING,
            deal_date=timezone.now().date()
        )

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.total_revenue == Decimal("70000.00")
        assert stats.total_cars_sold == 2

    def test_update_stats_ignores_pending_supplier_deals(self, dealership_factory, supplier_factory, car_model_factory):
        dealership = dealership_factory()
        supplier = supplier_factory()
        car_model = car_model_factory()

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=5,
            price_per_unit=Decimal("25000.00"),
            total_amount=Decimal("125000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=100,
            price_per_unit=Decimal("50000.00"),
            total_amount=Decimal("5000000.00"),
            status=SupplierDeal.Status.PENDING,
            deal_date=timezone.now().date()
        )

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.total_spent_on_suppliers == Decimal("125000.00")
        assert stats.total_cars_bought_from_suppliers == 5

    def test_update_stats_resets_when_deals_deleted(self, dealership_factory, customer_deal_factory):
        dealership = dealership_factory()

        deal = customer_deal_factory(dealership=dealership, quantity=2, price_per_unit=Decimal("35000.00"))

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)
        assert stats.total_revenue == Decimal("70000.00")

        deal.delete()

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.total_revenue == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.total_spent_on_suppliers == Decimal("0.00")
        assert stats.total_cars_bought_from_suppliers == 0
        assert stats.net_profit == Decimal("0.00")

    def test_update_stats_with_no_deals_returns_zero(self, dealership_factory):
        dealership = dealership_factory()

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.total_revenue == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.total_spent_on_suppliers == Decimal("0.00")
        assert stats.total_cars_bought_from_suppliers == 0
        assert stats.net_profit == Decimal("0.00")

    def test_update_stats_net_profit_calculation(self, dealership_factory, customer_deal_factory, supplier_factory,
                                                 car_model_factory):
        dealership = dealership_factory()
        supplier = supplier_factory()
        car_model = car_model_factory()

        customer_deal_factory(dealership=dealership, quantity=1, price_per_unit=Decimal("50000.00"))
        customer_deal_factory(dealership=dealership, quantity=1, price_per_unit=Decimal("30000.00"))

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=2,
            price_per_unit=Decimal("20000.00"),
            total_amount=Decimal("40000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=1,
            price_per_unit=Decimal("20000.00"),
            total_amount=Decimal("20000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        stats = dealership_stats_service.get_or_create_dealership_stats(dealership)

        assert stats.net_profit == Decimal("20000.00")