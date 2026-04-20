from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from src.apps.core.permissions import IsCustomer, IsCustomerOrDealership, IsDealership, IsSupplierOrDealership
from src.apps.deals.filters.deal_filter import CustomerDealFilter, SupplierDealFilter
from src.apps.deals.models import CustomerDeal, SupplierDeal
from src.apps.deals.serializer import (
    CustomerDealReadSerializer,
    CustomerDealWriteSerializer,
    SupplierDealReadSerializer,
    SupplierDealWriteSerializer,
)
from src.apps.deals.services.deal_service import deal_service


@extend_schema_view(
    list=extend_schema(
        description="Retrieve a list of all supplier deals for the current user. ",
        responses=SupplierDealReadSerializer(many=True),
        tags=["deals"],
    ),
    retrieve=extend_schema(
        description="Retrieve detailed information about a specific supplier deal by ID.",
        responses=SupplierDealReadSerializer,
        tags=["deals"],
    ),
    create=extend_schema(
        description="Create a new dealership-supplier deal. ",
        request=SupplierDealWriteSerializer,
        responses=SupplierDealReadSerializer,
        tags=["deals"],
    )
)
class DealershipSupplierDealViewSet(
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet
):
    queryset = SupplierDeal.objects.select_related("supplier","dealership", "car_model")
    filter_backends = (DjangoFilterBackend,)
    filterset_class = SupplierDealFilter

    def get_permissions(self):
        if self.action in ["retrieve", "list"]:
            permission_classes = [IsAuthenticated, IsSupplierOrDealership]
        else:
            permission_classes = [IsAuthenticated, IsDealership]
        return [permission() for permission in permission_classes]

    def get_serializer_class(self):
        if self.action in ["retrieve", "list"]:
            return SupplierDealReadSerializer
        return SupplierDealWriteSerializer

    def get_queryset(self):
        user = self.request.user

        if hasattr(user, "dealership_profile"):
            return self.queryset.filter(
                dealership=user.dealership_profile
            )

        if hasattr(user, "supplier_profile"):
            return self.queryset.filter(
                supplier=user.supplier_profile
            )

        return self.queryset.none()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        deal = deal_service(
            deal_class=SupplierDeal,
            source_entity=request.user.dealership_profile,
            target_entity=serializer.validated_data["supplier"],
            validated_data=serializer.validated_data
        )

        read_serializer = SupplierDealReadSerializer(deal, context={"request": request})
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)

@extend_schema_view(
    list=extend_schema(
        description="Retrieve a list of all customer-dealership deals for the current user. ",
        responses=CustomerDealReadSerializer(many=True),
        tags=["deals"],
    ),
    retrieve=extend_schema(
        description="Retrieve detailed information about a specific customer-dealership deal by ID.",
        responses=CustomerDealReadSerializer,
        tags=["deals"],
    ),
    create=extend_schema(
        description="Create a new customer-dealership deal (only for customers). ",
        request=CustomerDealWriteSerializer,
        responses=CustomerDealReadSerializer,
        tags=["deals"],
    )
)
class CustomerDealershipDealViewSet(
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet
):
    queryset = CustomerDeal.objects.select_related("customer", "dealership", "car_model")
    filter_backends = (DjangoFilterBackend,)
    filterset_class = CustomerDealFilter

    def get_permissions(self):
        if self.action in ["retrieve", "list"]:
            permission_classes = [IsAuthenticated, IsCustomerOrDealership]
        else:
            permission_classes = [IsAuthenticated, IsCustomer]
        return [permission() for permission in permission_classes]

    def get_serializer_class(self):
        if self.action in ["retrieve", "list"]:
            return CustomerDealReadSerializer
        return CustomerDealWriteSerializer

    def get_queryset(self):
        user = self.request.user

        if hasattr(user, "dealership_profile"):
            return self.queryset.filter(
                dealership=user.dealership_profile
            )

        if hasattr(user, "customer_profile"):
            return self.queryset.filter(
                customer=user.customer_profile
            )

        return self.queryset.none()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        deal = deal_service(
            deal_class=CustomerDeal,
            source_entity=request.user.customer_profile,
            target_entity=serializer.validated_data["dealership"],
            validated_data=serializer.validated_data
        )

        read_serializer = CustomerDealReadSerializer(deal, context={"request": request})
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)
