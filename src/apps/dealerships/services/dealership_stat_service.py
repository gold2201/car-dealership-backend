from decimal import Decimal

from django.db.models import Sum
from django.db.models.functions import Coalesce

from src.apps.dealerships.models import DealershipStats
from src.apps.deals.models import CustomerDeal, SupplierDeal


class DealershipStatService:
    def get_or_create_dealership_stats(self, dealership_profile):
        stats, _ = DealershipStats.objects.get_or_create(dealership=dealership_profile)
        return self._update_dealership_stats(stats)

    def _update_dealership_stats(self, stats):
        dealership = stats.dealership

        customer_deals = CustomerDeal.objects.filter(
            dealership=dealership,
            status=CustomerDeal.Status.COMPLETED
        )

        revenue_data = customer_deals.aggregate(
            total_revenue=Coalesce(Sum("total_amount"), Decimal("0.00")),
            total_cars_sold=Coalesce(Sum("quantity"), 0)
        )

        supplier_deals = SupplierDeal.objects.filter(
            dealership=dealership,
            status=SupplierDeal.Status.COMPLETED
        )

        expense_data = supplier_deals.aggregate(
            total_spent=Coalesce(Sum("total_amount"), Decimal("0.00")),
            total_cars_bought=Coalesce(Sum("quantity"), 0)
        )

        net_profit = revenue_data["total_revenue"] - expense_data["total_spent"]

        stats.total_revenue = revenue_data["total_revenue"]
        stats.total_cars_sold = revenue_data["total_cars_sold"]
        stats.total_spent_on_suppliers = expense_data["total_spent"]
        stats.total_cars_bought_from_suppliers = expense_data["total_cars_bought"]
        stats.net_profit = net_profit

        stats.save()
        return stats

dealership_stats_service = DealershipStatService()
