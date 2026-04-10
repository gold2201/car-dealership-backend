import django_filters

from src.apps.promotions.models import Promotion


class PromotionViewFilter(django_filters.FilterSet):
    brand = django_filters.CharFilter(field_name="car_model__brand__name", lookup_expr="iexact")
    model = django_filters.CharFilter(field_name="car_model__name", lookup_expr="iexact")
    discount_percent = django_filters.NumberFilter(field_name="discount_percent", lookup_expr="gte")
    end_date = django_filters.DateFilter(field_name="end_date", lookup_expr="gte")

    class Meta:
        model = Promotion
        fields = ()
