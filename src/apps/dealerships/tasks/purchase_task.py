import logging
from datetime import timedelta

from celery import shared_task
from django.db.models.aggregates import Sum
from django.utils import timezone

from src.apps.catalog.models import CarModel
from src.apps.dealerships.models import DealershipCarStock, DealershipProfile
from src.apps.dealerships.services.pricing_service import get_active_promotions_map
from src.apps.dealerships.services.purchase_service import process_demand_models, process_preferred_models
from src.apps.deals.models import CustomerDeal

logger = logging.getLogger(__name__)


@shared_task
def purchase_cars_task():
    promo_map = get_active_promotions_map()
    since_date = timezone.now() - timedelta(days=30)

    dealerships = DealershipProfile.objects.filter(is_active=True).prefetch_related("preferred_characteristic")
    dealership_ids = list(dealerships.values_list("id", flat=True))

    all_stocks = DealershipCarStock.objects.filter(dealership_id__in=dealership_ids)
    stocks_by_dealership = {}
    for s in all_stocks:
        stocks_by_dealership.setdefault(s.dealership_id, {})[s.car_model_id] = s.quantity_available

    sales_rows = (
        CustomerDeal.objects.filter(
            dealership_id__in=dealership_ids,
            deal_date__gte=since_date,
            status=CustomerDeal.Status.COMPLETED,
        )
        .values("dealership_id", "car_model_id")
        .annotate(total_sold=Sum("quantity"))
    )

    sales_by_dealership = {}
    car_model_ids = set()
    for row in sales_rows:
        d_id = row["dealership_id"]
        c_id = row["car_model_id"]
        sold = row["total_sold"] or 0
        car_model_ids.add(c_id)
        sales_by_dealership.setdefault(d_id, {})[c_id] = sold

    car_models_map = {cm.id: cm for cm in CarModel.objects.filter(id__in=car_model_ids)}

    for dealership in dealerships:
        try:
            process_preferred_models(dealership, promo_map, stocks_by_dealership)
            process_demand_models(dealership, promo_map, sales_by_dealership, stocks_by_dealership, car_models_map)
        except Exception as e:
            logger.error(f"Error processing dealership {dealership.name}: {e}", exc_info=True)
