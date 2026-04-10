from rest_framework.filters import BaseFilterBackend


class CustomSupplierCarOfferFilter(BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        if brand := request.query_params.get("brand"):
            queryset = queryset.filter(car_model__brand__name__iexact=brand)
        if model := request.query_params.get("model"):
            queryset = queryset.filter(car_model__name__iexact=model)
        if min_hp := request.query_params.get("min_hp"):
            queryset = queryset.filter(car_model__horse_power__gte=int(min_hp))
        if max_hp := request.query_params.get("max_hp"):
            queryset = queryset.filter(car_model__horse__power__lte=int(max_hp))

        return queryset
