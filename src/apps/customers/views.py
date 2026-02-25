from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from src.apps.core.custom_mixins.view_mixins import DestroyMixin, ProfileMixin
from src.apps.core.permissions import IsCustomer
from src.apps.customers.models import CustomerProfile, Offer
from src.apps.customers.serializer import (
    CustomerOfferReadSerializer,
    CustomerOfferWriteSerializer,
    CustomerProfileReadSerializer,
    CustomerProfileWriteSerializer,
    CustomerStatsReadSerializer,
)
from src.apps.customers.services.customer_stat_service import customer_stats_service
from src.apps.customers.tasks.customer_offer_task import process_offers_task


@extend_schema_view(
    create=extend_schema(
        description="Create a new customer profile for the authenticated user.",
        request=CustomerProfileWriteSerializer,
        responses={201: CustomerProfileReadSerializer},
        tags=["customers"],
    ),
    me=extend_schema(
        description="Retrieve the customer profile of the currently authenticated user.",
        responses={200: CustomerProfileReadSerializer},
        tags=["customers"],
    ),
    update_profile=extend_schema(
        description="Update the customer profile of the currently authenticated user.",
        responses={200: CustomerProfileReadSerializer},
        tags=["customers"],
    ),
    partial_update_profile=extend_schema(
        description="Partially update the customer profile of the currently authenticated user.",
        responses={200: CustomerProfileReadSerializer},
        tags=["customers"],
    ),
    delete_profile=extend_schema(
        description="Delete the customer profile of the currently authenticated user.",
        responses={204: status.HTTP_204_NO_CONTENT},
        tags=["customers"],
    ),
)
class CustomerProfileViewSet(ProfileMixin):
    profile_attr = "customer_profile"
    profile_model = CustomerProfile
    role_permission_class = IsCustomer
    read_serializer_class = CustomerProfileReadSerializer
    write_serializer_class = CustomerProfileWriteSerializer


@extend_schema_view(
    create=extend_schema(
        description="Create a new offer for the authenticated customer.",
        request=CustomerOfferWriteSerializer,
        responses={201: CustomerOfferReadSerializer},
        tags=["customers/offer"],
    ),
    list=extend_schema(
        description="Retrieve all offers belonging to the authenticated customer.",
        responses={200: CustomerOfferReadSerializer(many=True)},
        tags=["customers/offer"],
    ),
    destroy=extend_schema(
        description="Delete a customer offer.",
        responses={204: status.HTTP_204_NO_CONTENT},
        tags=["customers/offer"],
    )
)
class CustomerOfferViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    DestroyMixin,
    viewsets.GenericViewSet
):
    permission_classes = (IsAuthenticated, IsCustomer)

    def get_queryset(self):
        return Offer.objects.filter(customer__user=self.request.user, is_active=True)

    def get_serializer_class(self):
        if self.action == "create":
            return CustomerOfferWriteSerializer
        return CustomerOfferReadSerializer

    def perform_create(self, serializer):
        offer = serializer.save()
        process_offers_task.delay(offer.id)


@extend_schema_view(
    me=extend_schema(
        description="Retrieve statistics for the authenticated customer.",
        responses={200: CustomerStatsReadSerializer},
        tags=["customers/stats"],
    )
)
class CustomerStatsViewSet(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    permission_classes = (IsAuthenticated, IsCustomer)
    serializer_class = CustomerStatsReadSerializer

    def get_object(self):
        return customer_stats_service.get_or_create_customer_stats(
            self.request.user.customer_profile
        )

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
