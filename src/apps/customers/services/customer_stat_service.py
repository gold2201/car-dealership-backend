from decimal import Decimal

from django.db.models import Count, Max, Sum
from django.db.models.functions import Coalesce

from src.apps.customers.models import CustomerStats
from src.apps.deals.models import CustomerDeal


class CustomerStatService:
    def get_or_create_customer_stats(self, customer_profile):
        stats, _ = CustomerStats.objects.get_or_create(customer=customer_profile)
        return self._update_customer_stats(stats)

    def _update_customer_stats(self, stats):
        customer = stats.customer

        completed_deals = CustomerDeal.objects.filter(
            customer=customer,
            status=CustomerDeal.Status.COMPLETED
        )

        aggregated_data = completed_deals.aggregate(
            total_spent=Coalesce(Sum("total_amount"), Decimal("0.00")),
            total_purchases=Count("id"),
            total_cars_bought=Coalesce(Sum("quantity"), 0),
            last_purchase=Max("deal_date")
        )

        favorite_dealership_data = completed_deals.values("dealership").annotate(
            spent=Coalesce(Sum("total_amount"), Decimal("0.00"))
        ).order_by("-spent").first()

        stats.total_spent = aggregated_data["total_spent"]
        stats.total_purchases = aggregated_data["total_purchases"]
        stats.total_cars_bought = aggregated_data["total_cars_bought"]
        stats.last_purchase_date = aggregated_data["last_purchase"]

        if favorite_dealership_data:
            stats.favorite_dealership_id = favorite_dealership_data["dealership"]
        else:
            stats.favorite_dealership = None

        stats.save()
        return stats

customer_stats_service = CustomerStatService()

