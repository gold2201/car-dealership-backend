from rest_framework.routers import DefaultRouter

from src.apps.suppliers.views import SupplierCarOfferViewSet, SupplierProfileViewSet, SupplierStatsViewSet

router = DefaultRouter()
router.register("profile", SupplierProfileViewSet, basename="supplier-profile")
router.register("offers", SupplierCarOfferViewSet, basename="supplier-offer")
router.register("supplier-stats", SupplierStatsViewSet, basename="supplier-stat")

urlpatterns = router.urls
