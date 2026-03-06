from rest_framework.routers import DefaultRouter

from src.apps.suppliers.views import SupplierCarOfferViewSet, SupplierProfileViewSet

router = DefaultRouter()
router.register("supplier/profile", SupplierProfileViewSet, basename="supplier-profile")
router.register("supplier/offers", SupplierCarOfferViewSet, basename="supplier-offer")

urlpatterns = router.urls
