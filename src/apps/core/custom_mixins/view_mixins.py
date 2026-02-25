from typing import ClassVar

from django.db import models
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.serializers import Serializer

from src.apps.core.permissions import IsEmailVerified


class ProfileMixin(mixins.CreateModelMixin, viewsets.GenericViewSet):
    profile_attr: ClassVar[str]
    profile_model: ClassVar[type[models.Model]]
    role_permission_class: ClassVar[type[BasePermission]]
    read_serializer_class: ClassVar[type[Serializer]]
    write_serializer_class: ClassVar[type[Serializer]]


    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsEmailVerified()]
        if self.role_permission_class:
            return [IsAuthenticated(), IsEmailVerified(), self.role_permission_class()]
        return super().get_permissions()

    def get_serializer_class(self):
        action_serializers = {
            "create": self.write_serializer_class,
            "update_profile": self.write_serializer_class,
            "partial_update_profile": self.write_serializer_class,
            "get_profile": self.read_serializer_class,
            "me": self.read_serializer_class,
            "list": self.read_serializer_class,
            "retrieve": self.read_serializer_class,
        }

        if action_serializers.get(self.action):
            return action_serializers[self.action]

    def get_object(self):
        try:
            return getattr(self.request.user, self.profile_attr)
        except AttributeError:
            raise NotFound("Profile not found!!") from None

    @action(detail=False, methods=["get"])
    def me(self, request):
        profile = self.get_object()
        serializer = self.get_serializer(profile)
        return Response(serializer.data)

    @action(detail=False, methods=["put"])
    def update_profile(self, request):
        profile = self.get_object()
        serializer = self.get_serializer(profile, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    @action(detail=False, methods=["patch"])
    def partial_update_profile(self, request):
        profile = self.get_object()
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    @action(detail=False, methods=["delete"])
    def delete_profile(self, request):
        profile = self.get_object()

        if not profile.is_active:
            raise NotFound(f"{profile.is_active}, {profile.name} Profile not found")

        profile.is_active = False
        profile.save(update_fields=["is_active"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    def perform_update(self, serializer):
        serializer.save()

class DestroyMixin(mixins.DestroyModelMixin):

    def perform_destroy(self, instance):
        if not instance.is_active:
            raise NotFound(f"{instance} not found")

        instance.is_active = False
        instance.save(update_fields=["is_active"])
