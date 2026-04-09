from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated

from src.apps.core.custom_mixins.view_mixins import DestroyMixin, ProfileMixin
from src.apps.core.permissions import IsDealership
from src.apps.dealerships.models import (
    DealershipBestOffer,
    DealershipCarStock,
    DealershipCustomerStat,
    DealershipPreferredCharacteristic,
    DealershipProfile,
)
from src.apps.dealerships.serializer import (
    DealershipBestOfferReadSerializer,
    DealershipCarReadStockSerializer,
    DealershipCarWriteStockSerializer,
    DealershipCustomerStatReadSerializer,
    DealershipPreferredCharacteristicReadSerializer,
    DealershipPreferredCharacteristicWriteSerializer,
    DealershipProfileReadSerializer,
    DealershipProfileWriteSerializer,
)


@extend_schema_view(
    create=extend_schema(
        description="Create a new dealership profile for the authenticated user.",
        request=DealershipProfileWriteSerializer,
        responses={201: DealershipProfileReadSerializer},
        tags=["dealerships"],
    ),
    me=extend_schema(
        description="Retrieve the dealership profile of the currently authenticated user.",
        responses={200: DealershipProfileReadSerializer},
        tags=["dealerships"],
    ),
    update_profile=extend_schema(
        description="Update the dealership profile of the currently authenticated user.",
        responses={200: DealershipProfileReadSerializer},
        tags=["dealerships"],
    ),
    partial_update_profile=extend_schema(
        description="Partially update the dealership profile of the currently authenticated user.",
        responses={200: DealershipProfileReadSerializer},
        tags=["dealerships"],
    ),
    delete_profile=extend_schema(
        description="Delete the dealership profile of the currently authenticated user.",
        responses={204: status.HTTP_204_NO_CONTENT},
        tags=["dealerships"],
    ),
)
class DealershipProfileViewSet(ProfileMixin):
    profile_attr = "dealership_profile"
    profile_model = DealershipProfile
    role_permission_class = IsDealership
    read_serializer_class = DealershipProfileReadSerializer
    write_serializer_class = DealershipProfileWriteSerializer

@extend_schema_view(
    list=extend_schema(
        description="Retrieve all car stock items belonging to the authenticated dealership.",
        responses={
            200: DealershipCarReadStockSerializer(many=True)
        },
        tags=["dealerships/car-stock"],
    ),
    retrieve=extend_schema(
        description="Get detailed information about a specific car stock item by ID.",
        responses={
            200: DealershipCarReadStockSerializer
        },
        tags=["dealerships/car-stock"],
    ),
    create=extend_schema(
        description="Add a new car model to the dealership's stock.",
        request=DealershipCarWriteStockSerializer,
        responses={
            201: DealershipCarReadStockSerializer
        },
        tags=["dealerships/car-stock"],
    ),
    update=extend_schema(
        description="Fully update a car stock item by ID.",
        request=DealershipCarWriteStockSerializer,
        responses={
            200: DealershipCarReadStockSerializer
        },
        tags=["dealerships/car-stock"],
    ),
    partial_update=extend_schema(
        description="Partially update a car stock item by ID.",
        request=DealershipCarWriteStockSerializer,
        responses={200: DealershipCarReadStockSerializer},
        tags=["dealerships/car-stock"],
    ),
    destroy=extend_schema(
        description="Remove a car stock item from the dealership's stock by ID.",
        responses={
            204: OpenApiResponse(description="Car stock item successfully deleted")
        },
        tags=["dealerships/car-stock"],
    )
)
class DealershipCarStockViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.UpdateModelMixin,
    DestroyMixin,
    viewsets.GenericViewSet
):
    permission_classes = (IsAuthenticated, IsDealership)
    serializer_class = DealershipCarWriteStockSerializer

    def get_queryset(self):
        return (DealershipCarStock.objects.filter(
            dealership__user=self.request.user, is_active=True
        ).select_related("car_model"))

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return DealershipCarWriteStockSerializer
        return DealershipCarReadStockSerializer

    def perform_create(self, serializer):
        serializer.save()


@extend_schema_view(
    list=extend_schema(
        description="Retrieve all preferred characteristics for the authenticated dealership.",
        responses={
            200: DealershipPreferredCharacteristicReadSerializer(many=True)
        },
        tags=["dealerships/preferred-characteristic"],
    ),
    retrieve=extend_schema(
        description="Get detailed information about a specific preferred characteristic by ID.",
        responses={
            200: DealershipPreferredCharacteristicReadSerializer
        },
        tags=["dealerships/preferred-characteristic"],
    ),
    create=extend_schema(
        description="Create a new preferred characteristic for the dealership (engine type, body type, etc.).",
        request=DealershipPreferredCharacteristicWriteSerializer,
        responses={
            201: DealershipPreferredCharacteristicReadSerializer
        },
        tags=["dealerships/preferred-characteristic"],
    ),
    update=extend_schema(
        description="Fully update a preferred characteristic by ID.",
        request=DealershipPreferredCharacteristicWriteSerializer,
        responses={
            200: DealershipPreferredCharacteristicReadSerializer
        },
        tags=["dealerships/preferred-characteristic"],
    ),
    partial_update=extend_schema(
        description="Partially update a preferred characteristic by ID.",
        request=DealershipPreferredCharacteristicWriteSerializer,
        responses={200: DealershipPreferredCharacteristicReadSerializer},
        tags=["dealerships/preferred-characteristic"],
    ),
    destroy=extend_schema(
        description="Remove a preferred characteristic by ID.",
        responses={
            204: OpenApiResponse(description="Preferred characteristic successfully deleted")
        },
        tags=["dealerships/preferred-characteristic"],
    )
)
class DealershipPreferredCharacteristicViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.UpdateModelMixin,
    DestroyMixin,
    viewsets.GenericViewSet
):
    permission_classes = (IsAuthenticated, IsDealership)

    def get_queryset(self):
        return DealershipPreferredCharacteristic.objects.filter(dealership__user=self.request.user, is_active=True)

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return DealershipPreferredCharacteristicWriteSerializer
        return DealershipPreferredCharacteristicReadSerializer

    def perform_create(self, serializer):
        serializer.save()

    def perform_update(self, serializer):
        serializer.save()


@extend_schema_view(
    list=extend_schema(
        description="Retrieve all best supplier offers calculated for the authenticated dealership. ",
        responses={
            200: DealershipBestOfferReadSerializer(many=True)
        },
        tags=["dealerships/best-supplier-offer"],
    ),
    retrieve=extend_schema(
        description="Get detailed information about a specific best supplier offer by ID.",
        responses={
            200: DealershipBestOfferReadSerializer
        },
        tags=["dealerships/best-supplier-offer"],
    )
)
class DealershipBestOfferViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    permission_classes = (IsAuthenticated, IsDealership)
    serializer_class = DealershipBestOfferReadSerializer

    def get_queryset(self):
        return DealershipBestOffer.objects.filter(dealership__user=self.request.user).select_related(
            "car_model", "supplier"
        )


@extend_schema_view(
    list=extend_schema(
        description="Retrieve all customer statistics for the authenticated dealership. ",
        responses={
            200: DealershipCustomerStatReadSerializer(many=True)
        },
        tags=["dealerships/customer-stats"],
    ),
    retrieve=extend_schema(
        description="Get detailed statistics for a specific customer by ID.",
        responses={
            200: DealershipCustomerStatReadSerializer
        },
        tags=["dealerships/customer-stats"],
    )
)
class DealershipCustomerStatViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    permission_classes = (IsAuthenticated, IsDealership)
    serializer_class = DealershipCustomerStatReadSerializer

    def get_queryset(self):
        return DealershipCustomerStat.objects.filter(dealership__user=self.request.user).select_related("customer")
