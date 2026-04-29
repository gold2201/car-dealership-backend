from typing import ClassVar

from rest_framework import serializers

from src.apps.core.custom_mixins import serializer_mixins
from src.apps.customers.models import CustomerProfile, CustomerStats, Offer
from src.apps.users.models import UserRole


class CustomerProfileWriteSerializer(serializer_mixins.ProfileCreateMixin, serializers.ModelSerializer):
    profile_model: ClassVar = CustomerProfile
    role = UserRole.CUSTOMER
    profile_attr = "customer_profile"

    class Meta:
        model = CustomerProfile
        fields = ("first_name", "last_name", "phone_number")

    def validate_phone_number(self, value):
        import re

        value = value.strip()

        pattern = r"^\+?\d{10,15}$"

        if not re.match(pattern, value):
            raise serializers.ValidationError(
                f"Phone number must contain 10-15 digits and may start with '+'. {value}"
            )

        return value

class CustomerProfileReadSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email")

    class Meta:
        model = CustomerProfile
        fields = ("id", "first_name", "last_name", "phone_number",
                  "email", "balance", "updated_at", "created_at"
        )
        read_only_fields = fields

class CustomerOfferWriteSerializer(serializer_mixins.ProfileRelatedCreateMixin, serializers.ModelSerializer):
    profile_attr = "customer_profile"
    related_field = "customer"

    class Meta:
        model = Offer
        fields = ("car_model", "max_price")

    def validate_max_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Max price must be greater than zero."
            )

        return value

class CustomerOfferReadSerializer(serializers.ModelSerializer):
    customer = CustomerProfileReadSerializer()

    class Meta:
        model = Offer
        fields = ("id", "customer", "car_model", "max_price", "updated_at", "created_at")
        read_only_fields = fields


class CustomerStatsReadSerializer(serializers.ModelSerializer):
    customer = CustomerProfileReadSerializer(read_only=True)
    average_check = serializers.SerializerMethodField()

    class Meta:
        model = CustomerStats
        fields = (
            "id",
            "customer",
            "total_spent",
            "total_purchases",
            "total_cars_bought",
            "favorite_dealership",
            "last_purchase_date",
            "average_check",
            "updated_at",
            "created_at",
        )
        read_only_fields = fields

    def get_average_check(self, obj):
        if obj.total_purchases > 0:
            return round(obj.total_spent / obj.total_purchases, 2)
        return 0.00
