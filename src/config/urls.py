import debug_toolbar
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("__debug__/", include(debug_toolbar.urls)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/auth/", include("src.apps.users.urls")),
    path("api/v1/customers/", include("src.apps.customers.urls")),
    path("api/v1/dealership/", include("src.apps.dealerships.urls")),
    path("api/v1/supplier/", include("src.apps.suppliers.urls")),
    path("api/v1/catalog/", include("src.apps.catalog.urls")),
    path("api/v1/promotions/", include("src.apps.promotions.urls")),
    path("api/v1/deals/", include("src.apps.deals.urls")),
    path("api/v1/payments/", include("src.apps.payments.urls")),
    ]
