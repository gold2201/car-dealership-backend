import logging
from collections import defaultdict

from django.db.models import Q
from django.utils import timezone

from src.apps.catalog.models import CarModel
from src.apps.dealerships.services.pricing_service import (
    calculate_preferred_quantity,
    get_final_price_with_promotions,
)
from src.apps.deals.models import SupplierDeal
from src.apps.deals.services.deal_service import deal_service
from src.apps.suppliers.models import SupplierCarOffer

logger = logging.getLogger(__name__)

MIN_DAYS_THRESHOLD = 3
TARGET_DAYS = 10


def process_preferred_models(dealership, promo_map, stocks_by_dealership):
    preferred_list = list(dealership.preferred_characteristic.all())
    if not preferred_list:
        return

    stocks_map = stocks_by_dealership.get(dealership.id, {})

    all_offers = fetch_preferred_offers(preferred_list)

    offers_by_pref_id = group_offers_by_preferences(all_offers, preferred_list)

    needed_models = determine_needed_models(preferred_list, offers_by_pref_id, stocks_map)

    if not needed_models:
        return

    execute_preferred_purchases(dealership, needed_models, promo_map)


def fetch_preferred_offers(preferred_list):
    filter_pairs = {(pref.engine_type, pref.body_type) for pref in preferred_list}

    q_offers = Q()
    for engine_type, body_type in filter_pairs:
        q_offers |= Q(car_model__engine_type=engine_type, car_model__body_type=body_type)

    return SupplierCarOffer.objects.filter(
        q_offers,
        quantity_available__gt=0,
        supplier__is_active=True,
    ).select_related("supplier", "car_model")


def group_offers_by_preferences(all_offers, preferred_list):
    offers_by_pref_id = defaultdict(list)

    for offer in all_offers:
        for pref in preferred_list:
            if not offer_matches_preference(offer, pref):
                continue
            offers_by_pref_id[pref.id].append(offer)

    return offers_by_pref_id


def offer_matches_preference(offer, pref):
    if offer.car_model.engine_type != pref.engine_type or offer.car_model.body_type != pref.body_type:
        return False

    if not pref.preferences:
        return True

    return check_detailed_preferences(offer, pref.preferences)


def check_detailed_preferences(offer, preferences):
    car_model_fields = {f.name for f in CarModel._meta.get_fields()}

    for key, value in preferences.items():
        if key in car_model_fields:
            if getattr(offer.car_model, key, None) != value:
                return False
    return True


def determine_needed_models(preferred_list, offers_by_pref_id, stocks_map):
    needed_models = {}
    processed_models = set()

    for pref in preferred_list:
        for offer in offers_by_pref_id.get(pref.id, []):
            if offer.car_model_id in processed_models:
                continue

            stock = stocks_map.get(offer.car_model_id, 0)
            quantity = calculate_preferred_quantity(stock)
            if quantity == 0:
                continue

            if offer.car_model_id not in needed_models:
                needed_models[offer.car_model_id] = (offer.car_model, quantity)
            processed_models.add(offer.car_model_id)

    return needed_models


def execute_preferred_purchases(dealership, needed_models, promo_map):
    best_suppliers = get_best_suppliers(list(needed_models.values()), promo_map)

    for car_model_id, (car_model, quantity) in needed_models.items():
        best = best_suppliers.get(car_model_id)
        if not best:
            logger.warning(f"Dealership {dealership.name}: No supplier for {car_model.name}")
            continue

        try:
            create_purchase(
                dealership=dealership,
                supplier=best["owner"],
                car_model=car_model,
                quantity=quantity,
                final_price=best["final_price"],
                reason="preferred_model",
            )
            logger.info(
                f"Dealership {dealership.id}: Purchased {quantity} of {car_model.name} "
                f"from {best['owner'].name}"
            )
        except Exception as e:
            logger.error(f"Error creating purchase for {car_model.name}: {e}", exc_info=True)


def process_demand_models(
        dealership,
        promo_map,
        sales_by_dealership,
        stocks_by_dealership,
        car_models_map,
):
    sales_map = sales_by_dealership.get(dealership.id, {})
    if not sales_map:
        return

    stocks_map = stocks_by_dealership.get(dealership.id, {})
    needed_models = calculate_demand_needs(sales_map, stocks_map, car_models_map)

    if not needed_models:
        return

    best_suppliers = get_best_suppliers(list(needed_models.values()), promo_map)

    for car_model_id, (car_model, quantity) in needed_models.items():
        best = best_suppliers.get(car_model_id)
        if not best:
            logger.warning(f"No supplier for {car_model.name}")
            continue

        try:
            create_purchase(
                dealership=dealership,
                supplier=best["owner"],
                car_model=car_model,
                quantity=quantity,
                final_price=best["final_price"],
                reason="low_stock_demand",
            )
        except Exception:
            logger.warning(f"Purchase failed for {car_model.name}", exc_info=True)


def calculate_demand_needs(sales_map, stocks_map, car_models_map):
    needed_models = {}

    for car_model_id, sold in sales_map.items():
        car_model = car_models_map.get(car_model_id)
        if not car_model:
            continue

        stock = stocks_map.get(car_model_id, 0)
        demand_data = calculate_demand_for_model(sold=sold, stock=stock, days=30)

        if demand_data["avg_daily_sales"] == 0:
            continue
        if demand_data["avg_days_of_stock"] >= MIN_DAYS_THRESHOLD:
            continue

        quantity = calculate_order_quantity(demand_data, stock)
        if quantity <= 0:
            continue

        needed_models[car_model_id] = (car_model, quantity)

    return needed_models


def calculate_demand_for_model(sold, stock, days=30):
    if sold == 0:
        return {"avg_daily_sales": 0, "avg_days_of_stock": float("inf")}

    avg_daily_sales = sold / days
    avg_days_of_stock = stock / avg_daily_sales if avg_daily_sales > 0 else float("inf")

    return {"avg_daily_sales": avg_daily_sales, "avg_days_of_stock": avg_days_of_stock}


def calculate_order_quantity(demand_data, stock):
    avg_daily_sales = demand_data["avg_daily_sales"]
    target_stock = avg_daily_sales * TARGET_DAYS
    needed = target_stock - stock
    return max(0, int(needed))


def get_best_suppliers(model_quantity_pairs, promo_map):
    if not model_quantity_pairs:
        return {}

    q_filter = Q()
    quantities = {}
    for car_model, quantity in model_quantity_pairs:
        quantities[car_model.id] = quantity
        q_filter |= Q(car_model_id=car_model.id, quantity_available__gte=quantity)

    offers = SupplierCarOffer.objects.filter(
        q_filter,
        supplier__is_active=True,
    ).select_related("supplier", "car_model")

    offers_by_model = defaultdict(list)
    for offer in offers:
        offers_by_model[offer.car_model_id].append(offer)

    result = {}
    for car_model_id, offer_list in offers_by_model.items():
        quantity = quantities[car_model_id]
        best = get_best_offer(offer_list, promo_map, owner_field="supplier", quantity=quantity)
        if best:
            result[car_model_id] = best

    return result


def get_best_offer(queryset, promo_map, owner_field="supplier", quantity=1):
    items = list(queryset)
    if not items:
        return None

    best_item = None
    best_price = None

    for item in items:
        final_price = get_final_price_with_promotions(item, quantity, promo_map)
        if best_price is None or final_price < best_price:
            best_price = final_price
            best_item = item

    if best_item:
        owner = getattr(best_item, owner_field)
        return {
            "owner": owner,
            "final_price": best_price,
            "offer": best_item,
        }
    return None


def create_purchase(dealership, supplier, car_model, quantity, final_price, reason):
    total_amount = final_price * quantity

    deal_data = {
        "car_model": car_model,
        "quantity": quantity,
        "deal_date": timezone.now(),
        "price_per_unit": final_price,
        "status": SupplierDeal.Status.COMPLETED,
    }

    deal = deal_service(
        deal_class=SupplierDeal,
        source_entity=dealership,
        target_entity=supplier,
        validated_data=deal_data,
    )

    logger.info(
        f"PURCHASE LOG: "
        f"Dealership: {dealership.id} ({dealership.name}), "
        f"Supplier: {supplier.id} ({supplier.name}), "
        f"Car Model: {car_model.id} ({car_model.name}), "
        f"Quantity: {quantity}, "
        f"Price per unit: {final_price}, "
        f"Total amount: {total_amount}, "
        f"Reason: {reason}"
    )

    return deal
