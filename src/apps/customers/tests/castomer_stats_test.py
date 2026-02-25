import pytest
from decimal import Decimal

from src.apps.customers.models import CustomerStats
from src.apps.customers.services.customer_stat_service import customer_stats_service

pytestmark = pytest.mark.django_db


class TestCustomerStatService:

    def test_get_or_create_creates_new_stats(self, customer_profile):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats is not None
        assert stats.customer == customer_profile
        assert stats.total_spent == Decimal("0.00")
        assert stats.total_purchases == 0
        assert stats.total_cars_bought == 0
        assert stats.favorite_dealership is None
        assert stats.last_purchase_date is None

    def test_get_or_create_returns_existing_stats(self, customer_profile):
        stats1 = customer_stats_service.get_or_create_customer_stats(customer_profile)
        stats2 = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats1.id == stats2.id
        assert CustomerStats.objects.filter(customer=customer_profile).count() == 1

    def test_update_stats_with_completed_deal(self, customer_profile, completed_customer_deal):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("70000.00")
        assert stats.total_purchases == 1
        assert stats.total_cars_bought == 2
        assert stats.favorite_dealership == completed_customer_deal.dealership
        assert stats.last_purchase_date == completed_customer_deal.deal_date

    def test_update_stats_ignores_pending_deal(self, customer_profile, pending_customer_deal):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("0.00")
        assert stats.total_purchases == 0
        assert stats.total_cars_bought == 0
        assert stats.favorite_dealership is None

    def test_update_stats_ignores_canceled_deal(self, customer_profile, canceled_customer_deal):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("0.00")
        assert stats.total_purchases == 0
        assert stats.total_cars_bought == 0
        assert stats.favorite_dealership is None

    def test_update_stats_with_multiple_deals(self, customer_profile, completed_customer_deal,
                                              second_deal_same_dealership):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("115000.00")
        assert stats.total_purchases == 2
        assert stats.total_cars_bought == 3
        assert stats.favorite_dealership == completed_customer_deal.dealership

    def test_update_stats_favorite_dealership(self, customer_profile, completed_customer_deal,
                                              deal_with_other_dealership):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("120000.00")
        assert stats.total_purchases == 2
        assert stats.favorite_dealership == completed_customer_deal.dealership

    def test_update_stats_last_purchase_date(self, customer_profile, old_customer_deal, completed_customer_deal):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.last_purchase_date == completed_customer_deal.deal_date
        assert stats.last_purchase_date != old_customer_deal.deal_date

    def test_update_stats_ignores_other_customers_deals(self, customer_profile, completed_customer_deal,
                                                        other_customer_deal):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("70000.00")
        assert stats.total_purchases == 1
        assert stats.total_cars_bought == 2

    def test_update_stats_resets_when_no_deals(self, customer_profile, completed_customer_deal):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)
        assert stats.total_spent == Decimal("70000.00")

        completed_customer_deal.delete()

        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("0.00")
        assert stats.total_purchases == 0
        assert stats.total_cars_bought == 0
        assert stats.favorite_dealership is None
        assert stats.last_purchase_date is None

    def test_update_stats_with_no_deals_returns_zero(self, customer_profile):
        stats = customer_stats_service.get_or_create_customer_stats(customer_profile)

        assert stats.total_spent == Decimal("0.00")
        assert stats.total_purchases == 0
        assert stats.total_cars_bought == 0
        assert stats.favorite_dealership is None
        assert stats.last_purchase_date is None