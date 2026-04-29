import pycountry
from django_countries.serializer_fields import CountryField
from rest_framework import serializers

from src.apps.catalog.serializer import CarModelReadSerializer
from src.apps.core.custom_mixins import serializer_mixins
from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile, SupplierStats
from src.apps.users.models import UserRole


class SupplierProfileWriteSerializer(serializer_mixins.ProfileCreateMixin, serializers.ModelSerializer):
    profile_model = SupplierProfile
    role = UserRole.SUPPLIER
    profile_attr = "supplier_profile"

    class Meta:
        model = SupplierProfile
        fields = ("name", "founded_year", "country")

    def validate_country(self, value):
        try:
            country = pycountry.countries.lookup(value)
        except LookupError as e:
            raise serializers.ValidationError(
                "Country not recognized."
            ) from e
        return country.alpha_2

    def validate_founded_year(self, value):
        from django.utils import timezone

        current_year = timezone.now().year

        if value < 1800:
            raise serializers.ValidationError(
                "Founded year is too old."
            )

        if value > current_year:
            raise serializers.ValidationError(
                "Founded year cannot be in the future."
            )

        return value

class SupplierProfileReadSerializer(serializers.ModelSerializer):
    country = CountryField()

    class Meta:
        model = SupplierProfile
        fields = ("id", "name", "founded_year", "country", "balance", "updated_at", "created_at")
        read_only_fields = fields

class SupplierCarOfferWriteSerializer(serializer_mixins.ProfileRelatedCreateMixin, serializers.ModelSerializer):
    profile_attr = "supplier_profile"
    related_field = "supplier"

    class Meta:
        model = SupplierCarOffer
        fields = ("car_model", "price", "quantity_available")

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Price must be greater than 0."
            )

        return value

    def validate_quantity_available(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Quantity cannot be negative."
            )

        if value > 100_000:
            raise serializers.ValidationError(
                "Quantity is too large."
            )

        return value

class SupplierCarOfferReadSerializer(serializers.ModelSerializer):
    supplier = SupplierProfileReadSerializer()
    car_model = CarModelReadSerializer()

    class Meta:
        model = SupplierCarOffer
        fields = ("id","supplier","car_model","price","quantity_available", "updated_at", "created_at")
        read_only_fields = fields


class SupplierStatsReadSerializer(serializers.ModelSerializer):
    supplier = SupplierProfileReadSerializer(read_only=True)

    class Meta:
        model = SupplierStats
        fields = (
            "id",
            "supplier",
            "total_sales",
            "total_cars_sold",
            "active_dealerships",
            "best_dealership",
            "updated_at",
            "created_at",
        )
        read_only_fields = fields
