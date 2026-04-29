from rest_framework.routers import DefaultRouter

from src.apps.customers.views import CustomerOfferViewSet, CustomerProfileViewSet, CustomerStatsViewSet

router = DefaultRouter()
router.register("profile", CustomerProfileViewSet, basename="customer-profile")
router.register("offers", CustomerOfferViewSet, basename="customer-offer")
router.register("customer-stats", CustomerStatsViewSet, basename="customer-stat")

urlpatterns = router.urls
