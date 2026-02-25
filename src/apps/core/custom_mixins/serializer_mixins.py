from typing import ClassVar

from django.db import models
from rest_framework import serializers

from src.apps.users.models import UserRole


class ProfileCreateMixin:
    profile_model: ClassVar[type[models.Model] | None] = None
    role: ClassVar[UserRole | None] = None

    FORBIDDEN_ROLES = (UserRole.ADMIN,)
    ALL_PROFILE_ATTRS = ("customer_profile", "supplier_profile", "dealership_profile")

    def create(self, validated_data):
        if not self.profile_model or not self.role:
            raise NotImplementedError("ProfileCreateMixin requires profile_model or role to be set")

        user = self.context["request"].user

        if any(hasattr(user, attr) for attr in self.ALL_PROFILE_ATTRS):
            raise serializers.ValidationError(f"{self.profile_model.__name__} already exists")

        if self.role in self.FORBIDDEN_ROLES:
            raise serializers.ValidationError(
                "This role cannot be assigned via API"
            )

        user.role = self.role
        user.save(update_fields=["role"])

        return self.profile_model.objects.create(user=user, **validated_data)

class ProfileRelatedCreateMixin:
    profile_attr: ClassVar[str | None] = None
    related_field: ClassVar[str | None] = None

    def create(self, validated_data):
        if not self.profile_attr or not self.related_field:
            raise NotImplementedError("ProfileRelatedCreateMixin requires profile_attr and related_field to be set")

        user = self.context["request"].user

        if not hasattr(user, self.profile_attr):
            raise serializers.ValidationError(f"{self.profile_attr} does not exist")

        profile = getattr(user, self.profile_attr)

        return self.Meta.model.objects.create(**{self.related_field:profile}, **validated_data)
