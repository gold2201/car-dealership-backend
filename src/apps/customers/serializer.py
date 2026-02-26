from typing import ClassVar

from rest_framework import serializers

from src.apps.core.custom_mixins import serializer_mixins
from src.apps.customers.models import CustomerProfile, Offer
from src.apps.users.models import UserRole


class CustomerProfileWriteSerializer(serializer_mixins.ProfileCreateMixin, serializers.ModelSerializer):
    profile_model: ClassVar = CustomerProfile
    role = UserRole.CUSTOMER
    profile_attr = "customer_profile"

    class Meta:
        model = CustomerProfile
        fields = ("first_name", "last_name", "phone_number")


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

class CustomerOfferReadSerializer(serializers.ModelSerializer):
    customer = CustomerProfileReadSerializer()

    class Meta:
        model = Offer
        fields = ("id", "customer", "car_model", "max_price", "updated_at", "created_at")
        read_only_fields = fields
