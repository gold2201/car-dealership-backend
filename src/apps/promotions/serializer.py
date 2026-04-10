from typing import ClassVar

from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from src.apps.dealerships.serializer import DealershipProfileReadSerializer
from src.apps.promotions.models import Promotion
from src.apps.suppliers.serializer import SupplierProfileReadSerializer


class PromotionWriteSerializer(serializers.ModelSerializer):
    owner_type: ClassVar[serializers.SlugRelatedField] = serializers.SlugRelatedField(
        slug_field="model",
        queryset=ContentType.objects.all(),
    )
    owner_id: ClassVar[serializers.IntegerField] = serializers.IntegerField()

    class Meta:
        model = Promotion
        fields = (
            "owner_type",
            "owner_id",
            "promotion_type",
            "name",
            "description",
            "discount_percent",
            "start_date",
            "end_date",
            "car_model",
            "car_brand"
        )

    def validate_discount_percent(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Discount percent must be greater than 0."
            )

        if value > 100:
            raise serializers.ValidationError(
                "Discount percent cannot be greater than 100."
            )

        return value

    def validate(self, attrs):

        start_date = attrs.get("start_date")
        end_date = attrs.get("end_date")

        if start_date and end_date:
            if end_date <= start_date:
                raise serializers.ValidationError(
                    {"end_date": "End date must be later than start date."}
                )

        return attrs

class PromotionReadSerializer(serializers.ModelSerializer):
    owner_type: ClassVar[serializers.StringRelatedField] = serializers.StringRelatedField()
    owner: ClassVar[serializers.SerializerMethodField] = serializers.SerializerMethodField()

    class Meta:
        model = Promotion
        fields = (
            "id",
            "owner_type",
            "owner",
            "promotion_type",
            "name",
            "description",
            "discount_percent",
            "start_date",
            "end_date",
            "car_model",
            "car_brand",
            "updated_at",
            "created_at"
    )
        read_only_fields = fields

    def get_owner(self, obj) -> dict | None:
        user = obj.owner
        if obj.promotion_type == Promotion.PromotionType.SUPPLIER:
            if hasattr(user, "supplier_profile"):
                return SupplierProfileReadSerializer(user.supplier_profile).data
        elif obj.promotion_type == Promotion.PromotionType.DEALERSHIP:
            if hasattr(user, "dealership_profile"):
                return DealershipProfileReadSerializer(user.dealership_profile).data
        return None
