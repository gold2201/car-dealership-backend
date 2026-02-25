from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from src.apps.deals.models import SupplierDeal
from src.apps.suppliers.models import SupplierStats


class SupplierStatService:
    def get_or_create_supplier_stats(self, supplier_profile):
        stats, _ = SupplierStats.objects.get_or_create(supplier=supplier_profile)
        return self._update_supplier_stats(stats)

    def _update_supplier_stats(self, stats):
        supplier = stats.supplier

        completed_deals = SupplierDeal.objects.filter(
            supplier=supplier,
            status=SupplierDeal.Status.COMPLETED
        )

        aggregated_data = completed_deals.aggregate(
            total_sales=Coalesce(Sum("total_amount"), Decimal("0.00")),
            total_cars_sold=Coalesce(Sum("quantity"), 0),
            unique_dealerships=Count("dealership", distinct=True)
        )

        thirty_days_ago = timezone.now() - timedelta(days=30)
        active_dealerships_count = completed_deals.filter(
            deal_date__gte=thirty_days_ago
        ).values("dealership").distinct().count()

        best_dealership_data = completed_deals.values("dealership").annotate(
            sales=Coalesce(Sum("total_amount"), Decimal("0.00"))
        ).order_by("-sales").first()

        stats.total_sales = aggregated_data["total_sales"]
        stats.total_cars_sold = aggregated_data["total_cars_sold"]
        stats.active_dealerships = active_dealerships_count

        if best_dealership_data:
            stats.best_dealership_id = best_dealership_data["dealership"]
        else:
            stats.best_dealership = None

        stats.save()
        return stats

supplier_stats_service = SupplierStatService()
