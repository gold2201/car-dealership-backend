from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from src.apps.core.custom_mixins.view_mixins import DestroyMixin, ProfileMixin
from src.apps.core.permissions import IsSupplier
from src.apps.suppliers.custom_filters.supplier_car_offer_filter import CustomSupplierCarOfferFilter
from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile
from src.apps.suppliers.serializer import (
    SupplierCarOfferReadSerializer,
    SupplierCarOfferWriteSerializer,
    SupplierProfileReadSerializer,
    SupplierProfileWriteSerializer,
    SupplierStatsReadSerializer,
)
from src.apps.suppliers.services.supplier_stat_service import supplier_stats_service


@extend_schema_view(
    create=extend_schema(
        description="Create a new supplier profile for the authenticated user",
        request=SupplierProfileWriteSerializer,
        responses={201: SupplierProfileReadSerializer},
        tags=["suppliers"],
    ),
    me=extend_schema(
        description="Retrieve the supplier profile of the currently authenticated user.",
        responses={200: SupplierProfileReadSerializer},
        tags=["suppliers"],
    ),
    update_profile=extend_schema(
        description="Update the supplier profile of the currently authenticated user.",
        responses={200: SupplierProfileReadSerializer},
        tags=["suppliers"],
    ),
    partial_update_profile=extend_schema(
        description="Partially update the supplier profile of the currently authenticated user.",
        responses={200: SupplierProfileReadSerializer},
        tags=["suppliers"],
    ),
    delete_profile=extend_schema(
        description="Delete the supplier profile of the currently authenticated user.",
        responses={204: OpenApiResponse(description="Deleted successfully")},
        tags=["suppliers"],
    ),
)
class SupplierProfileViewSet(ProfileMixin):
    profile_attr = "supplier_profile"
    profile_model = SupplierProfile
    role_permission_class = IsSupplier
    read_serializer_class = SupplierProfileReadSerializer
    write_serializer_class = SupplierProfileWriteSerializer

@extend_schema_view(
    create=extend_schema(
        description="Create a new offer for the authenticated supplier.",
        request=SupplierCarOfferWriteSerializer,
        responses={201: SupplierCarOfferReadSerializer},
        tags=["suppliers/offer"],
    ),
    list=extend_schema(
        description="Retrieve all offers belonging to the authenticated supplier.",
        responses={200: SupplierCarOfferReadSerializer(many=True)},
        tags=["suppliers/offer"],
        parameters=[
            OpenApiParameter(
                name="brand",
                description="Filter by car brand",
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name="name",
                description="Filter by car model",
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name="min_horse_power",
                description="Horse power greater than",
                required=False,
                type=OpenApiTypes.INT,
            ),
            OpenApiParameter(
                name="max_horse_power",
                description="Horse power less than",
                required=False,
                type=OpenApiTypes.INT,
            ),
        ],
    ),
    destroy=extend_schema(
        description="Delete a supplier offer.",
        responses={204: OpenApiResponse(description="Deleted successfully")},
        tags=["suppliers/offer"],
    )
)
class SupplierCarOfferViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    DestroyMixin,
    viewsets.GenericViewSet,
):

    permission_classes = (IsAuthenticated, IsSupplier)
    filter_backends = (CustomSupplierCarOfferFilter,)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return SupplierCarOffer.objects.none()

        return SupplierCarOffer.objects.filter(supplier__user=self.request.user).select_related("supplier", "car_model")

    def get_serializer_class(self):
        if self.action == "create":
            return SupplierCarOfferWriteSerializer
        else:
            return SupplierCarOfferReadSerializer


@extend_schema_view(
    retrieve=extend_schema(
        description="Retrieve statistics for the authenticated supplier.",
        responses={200: SupplierStatsReadSerializer},
        tags=["suppliers/stats"],
    )
)
class SupplierStatsViewSet(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    permission_classes = (IsAuthenticated, IsSupplier)
    serializer_class = SupplierStatsReadSerializer

    def get_object(self):
        return supplier_stats_service.get_or_create_supplier_stats(
            self.request.user.supplier_profile
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)


