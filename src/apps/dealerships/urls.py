from rest_framework.routers import DefaultRouter

from src.apps.dealerships.views import (
    DealershipBestOfferViewSet,
    DealershipCarStockViewSet,
    DealershipCustomerStatViewSet,
    DealershipPreferredCharacteristicViewSet,
    DealershipProfileViewSet,
)

router = DefaultRouter()
router.register("profile", DealershipProfileViewSet, basename="dealership-profile")
router.register("stock", DealershipCarStockViewSet, basename="dealership-car-stock")
router.register("preferences", DealershipPreferredCharacteristicViewSet, basename="dealership-preferences")
router.register("best-offers", DealershipBestOfferViewSet, basename="dealership-best-offer")
router.register("customer-stats", DealershipCustomerStatViewSet, basename="dealership-customer-stat")

urlpatterns = router.urls
