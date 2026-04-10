from datetime import datetime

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


    def validate_year(self, value):
        current_year = datetime.now().year
        if not (1950 <= value.year <= current_year + 1):
            raise serializers.ValidationError(
                f"Year must be between 1950 and {current_year + 1}"
            )
        return value

    def validate_horse_power(self, value):
        if value <= 0:
            raise serializers.ValidationError("Horse power must be greater than 0")
        if value > 2000:
            raise serializers.ValidationError("Horse power is unrealistically high")
        return value

class CarModelReadSerializer(serializers.ModelSerializer):
    brand = CarBrandSerializer(read_only=True)

    class Meta:
        model = CarModel
        fields = (
            "id", "brand", "name", "year",
            "engine_type", "horse_power", "body_type", "updated_at", "created_at"
        )
        read_only_fields = fields

class CarModelFilterSerializer(serializers.ModelSerializer):
    brand = serializers.CharField(required=False)
    name = serializers.CharField(required=False)
    year = serializers.DateField(required=False)
    engine_type = serializers.CharField(required=False)
    body_type = serializers.CharField(required=False)
    min_horse_power = serializers.IntegerField(required=False)
    max_horse_power = serializers.IntegerField(required=False)
