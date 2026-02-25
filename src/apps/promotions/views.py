from django.contrib.contenttypes.models import ContentType
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from ..core.custom_mixins.view_mixins import DestroyMixin
from ..core.permissions import IsOwner, IsSupplierOrDealership
from .models import Promotion
from .serializer import PromotionReadSerializer, PromotionWriteSerializer


@extend_schema_view(
    list=extend_schema(
        description="Returns a list of all available promotions. Accessible by all users.",
        responses=PromotionReadSerializer(many=True),
        tags=["promotions"],
    ),
    retrieve=extend_schema(
        description="Returns details of a specific promotion by ID. Accessible by all users.",
        responses=PromotionReadSerializer,
        tags=["promotions"],
    ),
    my_promotions=extend_schema(
        description="Returns a list of dealership or supplier user promotion",
        responses=PromotionReadSerializer,
        tags=["promotions"],
    ),
    create=extend_schema(
        description="Creates a new promotion.",
        request=PromotionWriteSerializer,
        responses=PromotionReadSerializer,
        tags=["promotions"],
    ),
    update=extend_schema(
        description="Fully updates a promotion by ID.",
        request=PromotionWriteSerializer,
        responses=PromotionReadSerializer,
        tags=["promotions"],
    ),
    partial_update=extend_schema(
        description="Partially updates a promotion by ID.",
        request=PromotionWriteSerializer,
        responses=PromotionReadSerializer,
        tags=["promotions"],
    ),
    destroy=extend_schema(
        description="Deletes a promotion by ID.",
        responses=None,
        tags=["promotions"],
    ),
)
class PromotionViewSet(viewsets.ModelViewSet, DestroyMixin):
    queryset = Promotion.objects.select_related("car_model", "car_brand").all()

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return PromotionWriteSerializer
        return PromotionReadSerializer

    def get_permissions(self):

        if self.action in ["list", "retrieve"]:
            return [AllowAny()]

        if self.action == "create":
            return [IsAuthenticated(), IsSupplierOrDealership()]

        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsSupplierOrDealership(), IsOwner()]

        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def my_promotions(self, request):
        user = request.user
        user_ct = ContentType.objects.get_for_model(user)
        queryset = self.queryset.filter(owner_type=user_ct, owner_id=user.id)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
