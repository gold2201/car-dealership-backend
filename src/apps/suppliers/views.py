from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated

from src.apps.core.custom_mixins.view_mixins import ProfileMixin
from src.apps.core.permissions import IsSupplier
from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile
from src.apps.suppliers.serializer import (
    SupplierCarOfferReadSerializer,
    SupplierCarOfferWriteSerializer,
    SupplierProfileReadSerializer,
    SupplierProfileWriteSerializer,
)


@extend_schema_view(
    create=extend_schema(
        description="Create a new supplier profile for the authenticated user.",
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
        responses={204: status.HTTP_204_NO_CONTENT},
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
        request=SupplierProfileWriteSerializer,
        responses={201: SupplierCarOfferReadSerializer},
        tags=["suppliers/offer"],
    ),
    list=extend_schema(
        description="Retrieve all offers belonging to the authenticated supplier.",
        responses={200: SupplierCarOfferReadSerializer(many=True)},
        tags=["suppliers/offer"],
    ),
    destroy=extend_schema(
        description="Delete a supplier offer.",
        responses={204: status.HTTP_204_NO_CONTENT},
        tags=["suppliers/offer"],
    )
)
class SupplierCarOfferViewSet(mixins.CreateModelMixin,
                              mixins.ListModelMixin,
                              mixins.DestroyModelMixin,
                              viewsets.GenericViewSet):

    permission_classes = (IsAuthenticated, IsSupplier)

    def get_queryset(self):
        return SupplierCarOffer.objects.filter(supplier__user=self.request.user).select_related("supplier", "car_model")

    def get_serializer_class(self):
        if self.action == "create":
            return SupplierCarOfferWriteSerializer
        else:
            return SupplierCarOfferReadSerializer

    def perform_create(self, serializer):
        serializer.save()




