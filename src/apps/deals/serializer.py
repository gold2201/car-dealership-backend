from typing import ClassVar

from rest_framework import serializers

from src.apps.catalog.serializer import CarModelReadSerializer
from src.apps.customers.serializer import CustomerProfileReadSerializer
from src.apps.dealerships.serializer import DealershipProfileReadSerializer
from src.apps.deals.models import CustomerDeal, SupplierDeal
from src.apps.suppliers.serializer import SupplierProfileReadSerializer


class BaseDealReadSerializer(serializers.ModelSerializer):
    car_model_detail: ClassVar[CarModelReadSerializer] = CarModelReadSerializer(
        source="car_model", read_only=True
    )
    status_display: ClassVar[serializers.CharField] = serializers.CharField(
        source="get_status_display", read_only=True
    )

    class Meta:
        fields: ClassVar[tuple[str, ...]] = (
            "id",
            "car_model",
            "car_model_detail",
            "quantity",
            "price_per_unit",
            "total_amount",
            "status",
            "status_display",
            "deal_date",
            "created_at",
            "updated_at"
        )
        read_only_fields = fields

class SupplierDealWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierDeal
        fields: ClassVar[tuple[str, ...]] = (
            "supplier",
            "dealership",
            "car_model",
            "quantity",
            "price_per_unit",
            "deal_date"
        )

class SupplierDealReadSerializer(BaseDealReadSerializer):
    supplier: ClassVar[SupplierProfileReadSerializer] = SupplierProfileReadSerializer()
    dealership: ClassVar[DealershipProfileReadSerializer] = DealershipProfileReadSerializer()

    class Meta(BaseDealReadSerializer.Meta):
        model = SupplierDeal
        fields: ClassVar[tuple[str, ...]] = (
            *BaseDealReadSerializer.Meta.fields,
            "supplier",
            "dealership"
        )

class CustomerDealWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerDeal
        fields: ClassVar[tuple[str, ...]] = (
            "dealership",
            "customer",
            "car_model",
            "quantity",
            "price_per_unit",
            "deal_date",
            "stock_item"
        )

class CustomerDealReadSerializer(BaseDealReadSerializer):
    dealership: ClassVar[DealershipProfileReadSerializer] = DealershipProfileReadSerializer()
    customer: ClassVar[CustomerProfileReadSerializer] = CustomerProfileReadSerializer()
    stock_item: ClassVar[serializers.StringRelatedField] = serializers.StringRelatedField()

    class Meta(BaseDealReadSerializer.Meta):
        model = CustomerDeal
        fields: ClassVar[tuple[str, ...]] = (
            *BaseDealReadSerializer.Meta.fields,
            "dealership",
            "customer",
            "stock_item"
        )
