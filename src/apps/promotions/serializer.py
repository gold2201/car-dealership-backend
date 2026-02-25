from typing import ClassVar

from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from src.apps.promotions.models import Promotion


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

class PromotionReadSerializer(serializers.ModelSerializer):
    owner_type: ClassVar[serializers.StringRelatedField] = serializers.StringRelatedField()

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
