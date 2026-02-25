import django_filters

from src.apps.dealerships.models import (
    DealershipBestOffer,
    DealershipCarStock,
    DealershipCustomerStat,
)


class DealershipCarStockFilter(django_filters.FilterSet):
    brand = django_filters.CharFilter(field_name="car_model__brand__name", lookup_expr="iexact")
    model = django_filters.CharFilter(field_name="car_model__name", lookup_expr="iexact")
    min_quantity = django_filters.NumberFilter(field_name="quantity", lookup_expr="gte")
    max_quantity = django_filters.NumberFilter(field_name="quantity", lookup_expr="lte")

    class Meta:
        model = DealershipCarStock
        fields = ()

class DealershipBestOfferFilter(django_filters.FilterSet):
    model = django_filters.CharFilter(field_name="car_model__name", lookup_expr="iexact")
    supplier = django_filters.CharFilter(field_name="supplier__name", lookup_expr="icontains")
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")

    class Meta:
        model = DealershipBestOffer
        fields = ()


class DealershipCustomerStatFilter(django_filters.FilterSet):
    customer = django_filters.CharFilter(field_name="customer__user__username", lookup_expr="icontains")
    min_total_spent = django_filters.NumberFilter(field_name="total_spent", lookup_expr="gte")
    max_total_spent = django_filters.NumberFilter(field_name="total_spent", lookup_expr="lte")
    last_purchase_date = django_filters.DateFilter(field_name="last_purchase_date", lookup_expr="gte")

    class Meta:
        model = DealershipCustomerStat
        fields = ()
