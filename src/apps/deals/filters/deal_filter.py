import django_filters

from src.apps.deals.models import CustomerDeal, SupplierDeal


class BaseDealFilter(django_filters.FilterSet):
    model = django_filters.CharFilter(field_name="car_model__name", lookup_expr="iexact")
    min_price = django_filters.NumberFilter(   field_name="price",lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price",lookup_expr="lte")
    purchase_date = django_filters.DateFilter(field_name="purchase_date",lookup_expr="gte")


class CustomerDealFilter(BaseDealFilter):
    dealership = django_filters.CharFilter(field_name="dealership__name",lookup_expr="icontains")

    class Meta:
        model = CustomerDeal
        fields = ()

class SupplierDealFilter(BaseDealFilter):
    dealership = django_filters.CharFilter(field_name="dealership__name",lookup_expr="icontains")
    supplier = django_filters.CharFilter(field_name="supplier__name",lookup_expr="icontains")

    class Meta:
        model = SupplierDeal
        fields = ()
