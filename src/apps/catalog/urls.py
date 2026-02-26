from django.urls import path

from src.apps.catalog.views import (
    CarBrandListCreateAPIView,
    CarBrandRetrieveUpdateDestroyAPIView,
    CarModelListCreateAPIView,
    CarModelRetrieveUpdateDestroyAPIView,
)

urlpatterns = [

    path("brand/", CarBrandListCreateAPIView.as_view(), name="car-brand-list"),
    path("brand/<int:pk>/", CarBrandRetrieveUpdateDestroyAPIView.as_view(), name="car-brand-detail"),

    path("model/", CarModelListCreateAPIView.as_view(), name="car-model-list"),
    path("model/<int:pk>/", CarModelRetrieveUpdateDestroyAPIView.as_view(), name="car-model-detail"),

]
