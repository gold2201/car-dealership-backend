import logging

from celery import shared_task

from src.apps.customers.services.customer_purchase_service import process_offer

logger = logging.getLogger(__name__)

@shared_task
def process_offers_task(offer_id):

    try:
        process_offer(offer_id)
    except Exception as e:
        logger.error(f"Offer {offer_id} failed: {e}", exc_info=True)
