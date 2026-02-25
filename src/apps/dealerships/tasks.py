import logging
from collections import defaultdict
from datetime import timedelta

from celery import shared_task
from django.contrib.contenttypes.models import ContentType
from django.db.models.aggregates import Sum
from django.utils import timezone

from src.apps.catalog.models import CarModel
from src.apps.dealerships.models import DealershipCarStock, DealershipProfile
from src.apps.deals.models import CustomerDeal, SupplierDeal
from src.apps.deals.services.deal_service import deal_service
from src.apps.promotions.models import Promotion
from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile

logger = logging.getLogger(__name__)

MIN_DAYS_THRESHOLD = 3
TARGET_DAYS = 10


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
            dealership_id__in=dealership_ids, deal_date__gte=since_date, status=CustomerDeal.Status.COMPLETED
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


def process_preferred_models(dealership, promo_map, stocks_by_dealership):
    preferred_list = dealership.preferred_characteristic.all()

    stocks_map = stocks_by_dealership.get(dealership.id, {})

    processed_models = set()

    for pref in preferred_list:
        offers = get_matching_supplier_cars(pref)

        for offer in offers:
            try:
                if offer.car_model.id in processed_models:
                    continue

                stock = stocks_map.get(offer.car_model.id, 0)

                quantity = calculate_preferred_quantity(stock)

                if quantity == 0:
                    continue

                best_supplier = get_best_supplier_for_car(offer.car_model, quantity, promo_map)

                if not best_supplier:
                    logger.warning(f"Dealership {dealership.name}: No supplier with {offer.car_model.name} found")
                    continue

                create_purchase(
                    dealership=dealership,
                    supplier=best_supplier["supplier"],
                    car_model=offer.car_model,
                    quantity=quantity,
                    final_price=best_supplier["final_price"],
                    reason="preferred_model",
                )

                processed_models.add(offer.car_model.id)

                logger.info(
                    f"Dealership {dealership.id}: Purchased {quantity} of {offer.car_model.name} "
                    f"from {best_supplier['supplier'].name}"
                )

            except Exception as e:
                logger.error(
                    f"Error processing {offer.car_model.name} for dealership {dealership.id}: {e}", exc_info=True
                )


def get_matching_supplier_cars(preferred_characteristics):
    queryset = SupplierCarOffer.objects.filter(
        car_model__engine_type=preferred_characteristics.engine_type,
        car_model__body_type=preferred_characteristics.body_type,
        quantity_available__gt=0,
        supplier__is_active=True,
    ).select_related("supplier", "car_model")

    if preferred_characteristics.preferences:
        for key, value in preferred_characteristics.preferences.items():
            if key in [f.name for f in CarModel._meta.get_fields()]:
                queryset = queryset.filter(**{f"car_model__{key}": value})

    return queryset


def calculate_preferred_quantity(stock, min_required_stock=10):
    if stock < min_required_stock:
        return min_required_stock - stock
    return 0


def process_demand_models(dealership, promo_map, sales_by_dealership, stocks_by_dealership, car_models_map):
    sales_map = sales_by_dealership.get(dealership.id, {})
    if not sales_map:
        return

    stocks_map = stocks_by_dealership.get(dealership.id, {})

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

        best_supplier = get_best_supplier_for_car(car_model, quantity, promo_map)

        if not best_supplier:
            logger.warning(f"No supplier for {car_model.name}")
            continue

        try:
            create_purchase(
                dealership=dealership,
                supplier=best_supplier["supplier"],
                car_model=car_model,
                quantity=quantity,
                final_price=best_supplier["final_price"],
                reason="low_stock_demand",
            )
        except Exception:
            logger.warning(f"Purchase failed for {car_model.name}", exc_info=True)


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


def get_best_supplier_for_car(car_model, quantity, promo_map):
    offers = SupplierCarOffer.objects.filter(
        car_model=car_model, quantity_available__gte=quantity, supplier__is_active=True
    ).select_related("supplier")

    offers = list(offers)
    if not offers:
        return None

    offers_with_price = []
    for offer in offers:
        final_price = get_final_price_with_promotions(offer, quantity, promo_map)
        offers_with_price.append({"supplier": offer.supplier, "offer": offer, "final_price": final_price})

    offers_with_price.sort(key=lambda x: x["final_price"])

    return offers_with_price[0] if offers_with_price else None


def get_active_promotions_map():
    now = timezone.now().date()

    supplier_ct = ContentType.objects.get_for_model(SupplierProfile)

    promotions = Promotion.objects.filter(
        owner_type=supplier_ct,
        promotion_type=Promotion.PromotionType.SUPPLIER,
        start_date__lte=now,
        end_date__gte=now,
    ).select_related("car_model", "car_brand")

    promo_map = defaultdict(list)

    for promotion in promotions:
        key = (promotion.owner_id, promotion.car_model_id, promotion.car_brand_id)
        promo_map[key].append(promotion)

    return promo_map


def get_final_price_with_promotions(offer, quantity, promo_map):
    final_price = offer.price

    supplier_id = offer.supplier_id
    car_model_id = offer.car_model_id
    car_brand_id = offer.car_model.brand_id

    promotion = []

    promotion += promo_map.get((supplier_id, car_model_id, None), [])

    promotion += promo_map.get((supplier_id, None, car_brand_id), [])

    promotion += promo_map.get((supplier_id, None, None), [])

    if promotion:
        best_promo = max(promotion, key=lambda p: p.discount_percent)
        final_price *= 1 - best_promo.discount_percent / 100

    if quantity >= 10:
        final_price *= 0.95

    return final_price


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
        source_entity=dealership,  # Покупатель
        target_entity=supplier,  # Продавец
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
