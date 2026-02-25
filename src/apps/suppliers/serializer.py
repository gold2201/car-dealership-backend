from rest_framework import serializers

from src.apps.catalog.serializer import CarModelReadSerializer
from src.apps.core import mixins
from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile
from src.apps.users.models import UserRole


class SupplierProfileWriteSerializer(mixins.ProfileCreateMixin, serializers.ModelSerializer):
    profile_model = SupplierProfile
    role = UserRole.SUPPLIER
    profile_attr = "supplier_profile"

    class Meta:
        model = SupplierProfile
        fields = ("name", "founded_year", "country")

class SupplierProfileReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierProfile
        fields = ("id", "name", "founded_year", "country", "balance", "updated_at", "created_at")
        read_only_fields = fields

class SupplierCarOfferWriteSerializer(mixins.ProfileRelatedCreateMixin, serializers.ModelSerializer):
    profile_attr = "supplier_profile"
    related_field = "supplier"

    class Meta:
        model = SupplierCarOffer
        fields = ("car_model", "price", "quantity_available")

class SupplierCarOfferReadSerializer(serializers.ModelSerializer):
    supplier = SupplierProfileReadSerializer()
    car_model = CarModelReadSerializer()

    class Meta:
        model = SupplierCarOffer
        fields = ("id","supplier","car_model","price","quantity_available", "updated_at", "created_at")
        read_only_fields = fields

