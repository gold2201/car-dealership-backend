from rest_framework.routers import DefaultRouter

from src.apps.users.views import UserAuthViewSet

router = DefaultRouter()
router.register(r"users", UserAuthViewSet, basename="userauth")
urlpatterns = router.urls

