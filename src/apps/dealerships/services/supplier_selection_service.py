import logging

from src.apps.dealerships.models import DealershipBestOffer, DealershipCarStock
from src.apps.dealerships.services.pricing_service import get_best_supplier_for_car

logger = logging.getLogger(__name__)


def update_dealerships_best_offers(dealership, promo_map):
    stocks = DealershipCarStock.objects.filter(dealership=dealership).select_related("car_model")

    for stock in stocks:
        car_model = stock.car_model
        best_supplier = get_best_supplier_for_car(car_model, 1, promo_map)

        if not best_supplier:
            deleted, _ = DealershipBestOffer.objects.filter(
                dealership=dealership,
                car_model=car_model
            ).delete()
            if deleted:
                logger.info("Best supplier removed")
            continue

        supplier = best_supplier["supplier"]
        price = best_supplier["final_price"]
        update_best_offer(dealership, car_model, supplier, price)


def update_best_offer(dealership, car_model, supplier, price):
    best_offer = DealershipBestOffer.objects.filter(dealership=dealership, car_model=car_model).first()

    if not best_offer:
        DealershipBestOffer.objects.create(
            dealership=dealership,
            car_model=car_model,
            supplier=supplier,
            price=price
        )
        logger.info(
            f"Best supplier created: dealership={dealership.id}, "
            f"car={car_model.id}, supplier={supplier.id}, price={price}"
        )
        return

    if best_offer.supplier != supplier or best_offer.price != price:
        best_offer.supplier = supplier
        best_offer.price = price
        best_offer.save(update_fields=["supplier", "price"])
        logger.info(
            f"Best supplier updated: dealership={dealership.id}, "
            f"car={car_model.id}, "
            f"New {supplier.name}, "
            f"New {price}"
        )
