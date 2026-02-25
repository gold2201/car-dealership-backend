import pytest
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

from src.apps.dealerships.tests.factories import (
    SupplierFactory,
    DealershipFactory,
    CarModelFactory
)
from src.apps.suppliers.services.supplier_stat_service import supplier_stats_service
from src.apps.suppliers.models import SupplierStats
from src.apps.deals.models import SupplierDeal

pytestmark = pytest.mark.django_db


class TestSupplierStatService:

    def test_get_or_create_creates_new_stats(self):
        supplier = SupplierFactory()

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats is not None
        assert stats.supplier == supplier
        assert stats.total_sales == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.active_dealerships == 0
        assert stats.best_dealership is None

    def test_get_or_create_returns_existing_stats(self):
        supplier = SupplierFactory()

        stats1 = supplier_stats_service.get_or_create_supplier_stats(supplier)
        stats2 = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats1.id == stats2.id
        assert SupplierStats.objects.filter(supplier=supplier).count() == 1

    def test_update_stats_with_completed_deals(self):
        supplier = SupplierFactory()
        dealership1 = DealershipFactory()
        dealership2 = DealershipFactory()
        car_model = CarModelFactory()

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership1,
            car_model=car_model,
            quantity=2,
            price_per_unit=Decimal("25000.00"),
            total_amount=Decimal("50000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership2,
            car_model=car_model,
            quantity=3,
            price_per_unit=Decimal("30000.00"),
            total_amount=Decimal("90000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.total_sales == Decimal("140000.00")
        assert stats.total_cars_sold == 5
        assert stats.active_dealerships == 2

    def test_update_stats_ignores_pending_deals(self):
        supplier = SupplierFactory()
        dealership = DealershipFactory()
        car_model = CarModelFactory()

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=2,
            price_per_unit=Decimal("25000.00"),
            total_amount=Decimal("50000.00"),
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

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.total_sales == Decimal("50000.00")
        assert stats.total_cars_sold == 2

    def test_update_stats_ignores_canceled_deals(self):
        supplier = SupplierFactory()
        dealership = DealershipFactory()
        car_model = CarModelFactory()

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=2,
            price_per_unit=Decimal("25000.00"),
            total_amount=Decimal("50000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=5,
            price_per_unit=Decimal("40000.00"),
            total_amount=Decimal("200000.00"),
            status=SupplierDeal.Status.CANCELED,
            deal_date=timezone.now().date()
        )

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.total_sales == Decimal("50000.00")
        assert stats.total_cars_sold == 2

    def test_update_stats_active_dealerships_last_30_days(self):
        supplier = SupplierFactory()
        dealership1 = DealershipFactory()
        dealership2 = DealershipFactory()
        dealership3 = DealershipFactory()
        car_model = CarModelFactory()

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership1,
            car_model=car_model,
            quantity=1,
            price_per_unit=Decimal("10000.00"),
            total_amount=Decimal("10000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership2,
            car_model=car_model,
            quantity=1,
            price_per_unit=Decimal("10000.00"),
            total_amount=Decimal("10000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=(timezone.now() - timedelta(days=15)).date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership3,
            car_model=car_model,
            quantity=1,
            price_per_unit=Decimal("10000.00"),
            total_amount=Decimal("10000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=(timezone.now() - timedelta(days=45)).date()
        )

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.active_dealerships == 2
        assert stats.total_sales == Decimal("30000.00")
        assert stats.total_cars_sold == 3

    def test_update_stats_best_dealership(self):
        supplier = SupplierFactory()
        dealership1 = DealershipFactory()
        dealership2 = DealershipFactory()
        car_model = CarModelFactory()

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership1,
            car_model=car_model,
            quantity=5,
            price_per_unit=Decimal("30000.00"),
            total_amount=Decimal("150000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership2,
            car_model=car_model,
            quantity=2,
            price_per_unit=Decimal("40000.00"),
            total_amount=Decimal("80000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.best_dealership == dealership1
        assert stats.total_sales == Decimal("230000.00")
        assert stats.total_cars_sold == 7

    def test_update_stats_best_dealership_none_when_no_deals(self):
        supplier = SupplierFactory()

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.best_dealership is None
        assert stats.total_sales == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.active_dealerships == 0

    def test_update_stats_ignores_other_suppliers_deals(self):
        supplier1 = SupplierFactory()
        supplier2 = SupplierFactory()
        dealership = DealershipFactory()
        car_model = CarModelFactory()

        SupplierDeal.objects.create(
            supplier=supplier1,
            dealership=dealership,
            car_model=car_model,
            quantity=2,
            price_per_unit=Decimal("25000.00"),
            total_amount=Decimal("50000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        SupplierDeal.objects.create(
            supplier=supplier2,
            dealership=dealership,
            car_model=car_model,
            quantity=100,
            price_per_unit=Decimal("100000.00"),
            total_amount=Decimal("10000000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier1)

        assert stats.total_sales == Decimal("50000.00")
        assert stats.total_cars_sold == 2
        assert stats.active_dealerships == 1

    def test_update_stats_resets_when_deals_deleted(self):
        supplier = SupplierFactory()
        dealership = DealershipFactory()
        car_model = CarModelFactory()

        deal = SupplierDeal.objects.create(
            supplier=supplier,
            dealership=dealership,
            car_model=car_model,
            quantity=2,
            price_per_unit=Decimal("25000.00"),
            total_amount=Decimal("50000.00"),
            status=SupplierDeal.Status.COMPLETED,
            deal_date=timezone.now().date()
        )

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)
        assert stats.total_sales == Decimal("50000.00")

        deal.delete()

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.total_sales == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.active_dealerships == 0
        assert stats.best_dealership is None

    def test_update_stats_with_no_deals_returns_zero(self):
        supplier = SupplierFactory()

        stats = supplier_stats_service.get_or_create_supplier_stats(supplier)

        assert stats.total_sales == Decimal("0.00")
        assert stats.total_cars_sold == 0
        assert stats.active_dealerships == 0
        assert stats.best_dealership is None
