from src.apps.dealerships.models import DealershipCarStock


def get_available_dealership_stocks(offer):
    return DealershipCarStock.objects.filter(
        car_model=offer.car_model,
        price__lte=offer.max_price,
        quantity_available__gt=0
    ).select_related("dealership", "car_model__brand")
