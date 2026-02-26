from rest_framework.routers import DefaultRouter

from src.apps.deals.views import CustomerDealershipDealViewSet, DealershipSupplierDealViewSet

router = DefaultRouter()
router.register("dealership-supplier", DealershipSupplierDealViewSet, basename="dealership-supplier-deal")
router.register("customer-dealership", CustomerDealershipDealViewSet, basename="customer-dealership-deal")

urlpatterns = router.urls
