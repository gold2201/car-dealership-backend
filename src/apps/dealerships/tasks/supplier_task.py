import logging

from celery import shared_task

from src.apps.dealerships.models import DealershipProfile
from src.apps.dealerships.services.pricing_service import get_active_promotions_map
from src.apps.dealerships.services.supplier_selection_service import update_dealerships_best_offers
from src.apps.promotions.models import Promotion
from src.apps.suppliers.models import SupplierProfile

logger = logging.getLogger(__name__)


@shared_task
def update_best_suppliers_task():
    promo_map = get_active_promotions_map(SupplierProfile, Promotion.PromotionType.SUPPLIER)
    dealerships = DealershipProfile.objects.filter(is_active=True)

    for dealership in dealerships:
        try:
            update_dealerships_best_offers(dealership, promo_map)
        except Exception as e:
            logger.error(
                f"Error updating best offers for dealership {dealership.name}: {e}",
                exc_info=True
            )
