import logging

from django.db import transaction
from django.utils import timezone

from src.apps.customers.models import Offer
from src.apps.customers.services.selection_service import get_available_dealership_stocks
from src.apps.dealerships.models import DealershipProfile
from src.apps.dealerships.services.pricing_service import get_active_promotions_map
from src.apps.dealerships.services.purchase_service import get_best_offer
from src.apps.deals.models import CustomerDeal
from src.apps.deals.services.deal_service import deal_service
from src.apps.promotions.models import Promotion

logger = logging.getLogger(__name__)


def process_offer(offer_id):
    with transaction.atomic():
        offer = (
            Offer.objects
            .select_for_update(of=["self"])
            .select_related(
                "customer",
                "car_model",
                "car_model__brand",
                "deal"
            )
            .get(id=offer_id)
        )

        if offer.deal and offer.deal.status != CustomerDeal.Status.PENDING:
            logger.info(
                f"Offer {offer.id} skipped: deal already processed "
                f"(status={offer.deal.status})"
            )
            return

        promo_map = get_active_promotions_map(
            owner_model=DealershipProfile,
            promotion_type=Promotion.PromotionType.DEALERSHIP
        )

        stocks = get_available_dealership_stocks(offer)

        if not stocks:
            return mark_offer_failed(offer, "No dealership stocks found")

        best_offer = get_best_offer(
            queryset=stocks,
            promo_map=promo_map,
            owner_field="dealership",
            quantity=1,
        )

        if not best_offer:
            logger.warning(f"Offer {offer.id}: no suitable dealership found")
            return mark_offer_failed(offer, "No suitable dealership")

        deal = create_customer_deal(offer, best_offer)

        offer.deal = deal
        offer.save(update_fields=["deal"])

        return deal


def create_customer_deal(offer, best_offer):
    deal = deal_service(
        deal_class=CustomerDeal,
        source_entity=offer.customer,
        target_entity=best_offer["owner"],
        validated_data={
            "car_model": offer.car_model,
            "quantity": 1,
            "deal_date": timezone.now().date(),
            "price_per_unit": best_offer["final_price"],
            "status": CustomerDeal.Status.COMPLETED
        }
    )

    logger.info(
        f"CUSTOMER PURCHASE LOG: "
        f"Customer: {offer.customer.id} ({offer.customer.last_name}), "
        f"Dealership: {best_offer['owner'].id} ({best_offer['owner'].name}), "
        f"Car Model: {offer.car_model.id} ({offer.car_model.name}), "
        f"Price per unit: {best_offer['final_price']}, "
    )

    return deal


def mark_offer_failed(offer, reason):
    logger.warning(f"FAILED offer {offer.id}: {reason}")

    if offer.deal:
        offer.deal.status = CustomerDeal.Status.CANCELED
        offer.deal.save(update_fields=["status"])

    logger.info(f"Deal status set to CANCELED for offer {offer.id}")
