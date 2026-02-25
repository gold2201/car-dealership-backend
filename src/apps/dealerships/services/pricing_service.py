from collections import defaultdict
from decimal import Decimal

from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

from src.apps.catalog.models import CarModel
from src.apps.promotions.models import Promotion
from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile


def get_best_supplier_for_car(car_model, quantity, promo_map):
    offers = SupplierCarOffer.objects.filter(
        car_model=car_model,
        quantity_available__gte=quantity,
        supplier__is_active=True
    ).select_related("supplier")

    offers = list(offers)
    if not offers:
        return None

    offers_with_price = []
    for offer in offers:
        final_price = get_final_price_with_promotions(offer, quantity, promo_map)
        offers_with_price.append({
            "supplier": offer.supplier,
            "offer": offer,
            "final_price": final_price
        })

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
        discount = Decimal(best_promo.discount_percent) / Decimal("100")
        final_price *= (Decimal("1") - discount)

    if quantity >= 10:
        final_price *= Decimal("0.95")

    return final_price


def calculate_preferred_quantity(stock, min_required_stock=10):
    if stock < min_required_stock:
        return min_required_stock - stock
    return 0


def get_matching_supplier_cars(preferred_characteristics):
    queryset = SupplierCarOffer.objects.filter(
        car_model__engine_type=preferred_characteristics.engine_type,
        car_model__body_type=preferred_characteristics.body_type,
        quantity_available__gt=0,
        supplier__is_active=True
    ).select_related("supplier", "car_model")

    if preferred_characteristics.preferences:
        for key, value in preferred_characteristics.preferences.items():
            if key in [f.name for f in CarModel._meta.get_fields()]:
                queryset = queryset.filter(**{f"car_model__{key}": value})
    return queryset
