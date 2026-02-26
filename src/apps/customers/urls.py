from rest_framework.routers import DefaultRouter

from src.apps.customers.views import CustomerOfferViewSet, CustomerProfileViewSet

router = DefaultRouter()
router.register("customers/profile", CustomerProfileViewSet, basename="customer-profile")
router.register("customers/offers", CustomerOfferViewSet, basename="customer-offer")

urlpatterns = router.urls
