from rest_framework.routers import DefaultRouter

from src.apps.customers.views import CustomerOfferViewSet, CustomerProfileViewSet

router = DefaultRouter()
router.register("profile", CustomerProfileViewSet, basename="customer-profile")
router.register("offers", CustomerOfferViewSet, basename="customer-offer")

urlpatterns = router.urls
