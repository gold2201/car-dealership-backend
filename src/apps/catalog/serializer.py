from rest_framework import serializers

from src.apps.catalog.models import CarBrand, CarModel


class CarBrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarBrand
        fields = ("id", "name")


class CarModelWriteSerializer(serializers.ModelSerializer):
    brand_id = serializers.PrimaryKeyRelatedField(
        queryset=CarBrand.objects.all(), source="brand"
    )

    class Meta:
        model = CarModel
        fields = (
            "brand_id", "name", "year",
            "engine_type", "horse_power", "body_type"
        )

class CarModelReadSerializer(serializers.ModelSerializer):
    brand = CarBrandSerializer(read_only=True)

    class Meta:
        model = CarModel
        fields = (
            "id", "brand", "name", "year",
            "engine_type", "horse_power", "body_type", "updated_at", "created_at"
        )
        read_only_fields = fields
