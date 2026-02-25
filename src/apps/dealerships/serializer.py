from rest_framework import serializers

from src.apps.catalog.models import BodyType, EngineType
from src.apps.catalog.serializer import CarModelReadSerializer
from src.apps.core.custom_mixins import serializer_mixins
from src.apps.dealerships.models import (
    DealershipBestOffer,
    DealershipCarStock,
    DealershipPreferredCharacteristic,
    DealershipProfile,
    DealershipStats,
)
from src.apps.suppliers.serializer import SupplierProfileReadSerializer
from src.apps.users.models import UserRole


class DealershipProfileWriteSerializer(serializer_mixins.ProfileCreateMixin, serializers.ModelSerializer):
    profile_model = DealershipProfile
    role = UserRole.DEALERSHIP
    profile_attr = "dealership_profile"

    class Meta:
        model = DealershipProfile
        fields = ("name","location")

class DealershipProfileReadSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email")

    class Meta:
        model = DealershipProfile
        fields = ("id", "name", "location", "balance", "email", "updated_at", "created_at")
        read_only_fields = fields

class DealershipCarWriteStockSerializer(serializer_mixins.ProfileRelatedCreateMixin, serializers.ModelSerializer):
    profile_attr = "dealership_profile"
    related_field = "dealership"

    class Meta:
        model = DealershipCarStock
        fields = ("car_model", "quantity_available", "price")

    def validate_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError("Quantity cannot be negative")

        return value

class DealershipCarReadStockSerializer(serializers.ModelSerializer):
    car_model = CarModelReadSerializer()
    class Meta:
        model = DealershipCarStock
        fields = ("id", "car_model", "quantity_available", "updated_at", "created_at", "price")
        read_only_fields = fields

class DealershipPreferredCharacteristicWriteSerializer(
    serializer_mixins.ProfileRelatedCreateMixin,
    serializers.ModelSerializer
):
    profile_attr = "dealership_profile"
    related_field = "dealership"

    class Meta:
        model = DealershipPreferredCharacteristic
        fields = ("engine_type", "body_type", "preferences")

    def validate_engine_type(self, value):
        if value not in EngineType.values:
            raise serializers.ValidationError("Invalid engine type")
        return value

    def validate_body_type(self, value):
        if value not in BodyType.values:
            raise serializers.ValidationError("Invalid body type")
        return value

class DealershipPreferredCharacteristicReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = DealershipPreferredCharacteristic
        fields = ("id", "engine_type", "body_type", "preferences", "updated_at", "created_at")

class DealershipBestOfferReadSerializer(serializers.ModelSerializer):
    supplier = SupplierProfileReadSerializer()
    class Meta:
        model = DealershipBestOffer
        fields = ("id", "car_model", "supplier", "price", "updated_at", "created_at")
        read_only_fields = fields


class DealershipStatsReadSerializer(serializers.ModelSerializer):
    dealership = DealershipProfileReadSerializer(read_only=True)
    average_check = serializers.SerializerMethodField()

    class Meta:
        model = DealershipStats
        fields = (
            "id",
            "dealership",
            "total_revenue",
            "total_cars_sold",
            "total_spent_on_suppliers",
            "total_cars_bought_from_suppliers",
            "net_profit",
            "average_check",
            "updated_at",
            "created_at",
        )
        read_only_fields = fields

    def get_average_check(self, obj):
        if obj.total_cars_sold > 0:
            return round(obj.total_revenue / obj.total_cars_sold, 2)
        return 0.00
