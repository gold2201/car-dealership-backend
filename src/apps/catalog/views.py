from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from src.apps.catalog.models import CarBrand, CarModel
from src.apps.catalog.serializer import (
    CarBrandSerializer,
    CarModelFilterSerializer,
    CarModelReadSerializer,
    CarModelWriteSerializer,
)


class PublicGetAdminWriteAPIView(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAdminUser()]

@extend_schema_view(
    get=extend_schema(
        description="Retrieve the list of all car brands",
        parameters=[
            OpenApiParameter(
                name="ordering",
                description="Ordering by field (example: name or -name)",
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name="brand",
                description="Filter by brand name (exact match)",
                required=False,
                type=OpenApiTypes.STR,
            ),
        ],
        responses=CarBrandSerializer(many=True),
        tags=["Car Brands"],
    ),
    post=extend_schema(
        description="Create a new car brand (admin only)",
        request=CarBrandSerializer,
        responses={201: CarBrandSerializer},
        tags=["Car Brands"],
    ),
)
class CarBrandListCreateAPIView(PublicGetAdminWriteAPIView):

    def get(self, request):
        queryset = CarBrand.objects.all()

        brand = request.query_params.get("brand")
        if brand:
            queryset = queryset.filter(name__iexact=brand)

        ordering = request.query_params.get("ordering")
        if ordering:
            queryset = queryset.order_by(ordering)

        serializer = CarBrandSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CarBrandSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@extend_schema_view(
    get=extend_schema(
        description="Get car brand by ID",
        responses=CarBrandSerializer,
        tags=["Car Brands"],
    ),
    put=extend_schema(
        request=CarBrandSerializer,
        responses=CarBrandSerializer,
        tags=["Car Brands"],
    ),
    patch=extend_schema(
        request=CarBrandSerializer,
        responses=CarBrandSerializer,
        tags=["Car Brands"],
    ),
    delete=extend_schema(
        responses={204: None},
        tags=["Car Brands"],
    ),
)
class CarBrandRetrieveUpdateDestroyAPIView(PublicGetAdminWriteAPIView):

    def get_object(self, pk):
        return  get_object_or_404(CarBrand, pk=pk)

    def get(self, request, pk):
        brand = self.get_object(pk)
        serializer = CarBrandSerializer(brand)
        return Response(serializer.data)

    def put(self, request, pk):
        brand = self.get_object(pk)
        serializer = CarBrandSerializer(brand, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        brand = self.get_object(pk)
        serializer = CarBrandSerializer(brand, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        brand = self.get_object(pk)

        if not brand.is_active:
            raise NotFound("Brand not found")
        brand.is_active = False
        brand.save(update_fields=["is_active"])

        return Response(status=status.HTTP_204_NO_CONTENT)

@extend_schema_view(
    get=extend_schema(
        description="Retrieve all car models",
        responses=CarModelReadSerializer(many=True),
        parameters=[
            OpenApiParameter(
                name="brand",
                description="Filter car models by brand name",
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name="name",
                description="Filter car models by model name",
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name="year",
                description="Filter car models by year (YYYY-MM-DD)",
                required=False,
                type=OpenApiTypes.DATE,
            ),
            OpenApiParameter(
                name="engine_type",
                description="Filter car models by engine type (DIESEL, PETROL, ELECTRIC, HYBRID)",
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name="body_type",
                description="Filter car models by body type (SEDAN, SUV, HATCHBACK, COUPE)",
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name="min_horse_power",
                description="Filter car models with horse power greater than or equal to this value",
                required=False,
                type=OpenApiTypes.INT,
            ),
            OpenApiParameter(
                name="max_horse_power",
                description="Filter car models with horse power less than or equal to this value",
                required=False,
                type=OpenApiTypes.INT,
            ),
        ],
        tags=["Car Models"],
    ),
    post=extend_schema(
        request=CarModelWriteSerializer,
        responses={201: CarModelReadSerializer},
        tags=["Car Models"],
    ),
)
class CarModelListCreateAPIView(PublicGetAdminWriteAPIView):
    class CarModelListCreateAPIView(PublicGetAdminWriteAPIView):

        def get_queryset(self):
            queryset = CarModel.objects.select_related("brand")

            serializer = CarModelFilterSerializer(data=self.request.query_params)
            serializer.is_valid(raise_exception=True)
            data = serializer.validated_data

            q_filter = Q()

            if brand := data.get("brand"):
                q_filter &= Q(brand__name__iexact=brand)

            if name := data.get("name"):
                q_filter &= Q(name__iexact=name)

            if year := data.get("year"):
                q_filter &= Q(year=year)

            if engine_type := data.get("engine_type"):
                q_filter &= Q(engine_type__iexact=engine_type)

            if body_type := data.get("body_type"):
                q_filter &= Q(body_type__iexact=body_type)

            if min_hp := data.get("min_horse_power"):
                q_filter &= Q(horse_power__gte=min_hp)

            if max_hp := data.get("max_horse_power"):
                q_filter &= Q(horse_power__lte=max_hp)

            return queryset.filter(q_filter)

    def get(self, request):
        queryset = self.get_queryset()
        serializer = CarModelReadSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CarModelWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@extend_schema_view(
    get=extend_schema(
        responses=CarModelReadSerializer,
        tags=["Car Models"],
    ),
    put=extend_schema(
        request=CarModelWriteSerializer,
        responses=CarModelReadSerializer,
        tags=["Car Models"],
    ),
    patch=extend_schema(
        request=CarModelWriteSerializer,
        responses=CarModelReadSerializer,
        tags=["Car Models"],
    ),
    delete=extend_schema(
        responses={204: None},
        tags=["Car Models"],
    ),
)
class CarModelRetrieveUpdateDestroyAPIView(PublicGetAdminWriteAPIView):

    def get_object(self, pk):
        return get_object_or_404(CarModel, id=pk)

    def get(self, request, pk):
        model = self.get_object(pk)
        serializer = CarModelReadSerializer(model)
        return Response(serializer.data)

    def put(self, request, pk):
        model = self.get_object(pk)
        serializer = CarModelWriteSerializer(model, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        model = self.get_object(pk)
        serializer = CarModelWriteSerializer(model, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        model = self.get_object(pk)

        if not model.is_active:
            raise NotFound("Model not found")
        model.is_active = False
        model.save(update_fields=["is_active"])

        return Response(status=status.HTTP_204_NO_CONTENT)
