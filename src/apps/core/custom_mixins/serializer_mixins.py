from typing import ClassVar

from django.db import models
from rest_framework import serializers

from src.apps.users.models import UserRole


class ProfileCreateMixin:
    profile_model: ClassVar[type[models.Model] | None] = None
    role: ClassVar[UserRole | None] = None
    profile_attr: ClassVar[str | None] = None

    def create(self, validated_data):
        if self.profile_model is None or self.profile_attr is None or self.role is None:
            raise NotImplementedError("ProfileCreateMixin requires profile_model, profile_attr and role to be set")

        user = self.context["request"].user

        if hasattr(user, self.profile_attr):
            raise serializers.ValidationError(f"{self.profile_model.__name__} already exists")

        user.role = self.role
        user.save(update_fields=["role"])

        return self.profile_model.objects.create(user=user, **validated_data)

class ProfileRelatedCreateMixin:
    profile_attr: ClassVar[str | None] = None
    related_field: ClassVar[str | None] = None

    def create(self, validated_data):
        if self.profile_attr is None or self.related_field is None:
            raise NotImplementedError("ProfileRelatedCreateMixin requires profile_attr and related_field to be set")

        user = self.context["request"].user

        if not hasattr(user, self.profile_attr):
            raise serializers.ValidationError(f"{self.profile_attr} does not exist")

        profile = getattr(user, self.profile_attr)

        return self.Meta.model.objects.create(**{self.related_field:profile}, **validated_data)
