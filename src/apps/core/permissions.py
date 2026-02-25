from typing import ClassVar

from rest_framework.permissions import BasePermission

from src.apps.users.models import UserRole


class HasRole(BasePermission):
    allowed_roles: ClassVar[tuple[UserRole, ...]] = (
        UserRole.CUSTOMER,
        UserRole.DEALERSHIP,
        UserRole.SUPPLIER
    )

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in self.allowed_roles

class IsOwner(BasePermission):

    def has_object_permission(self, request, view, obj):
        return obj.owner_id == request.user.id

class IsEmailVerified(BasePermission):
    message = "User is not active (email not verified)."

    def has_permission(self, request, view):
        return request.user and request.user.email_verified

class IsCustomer(HasRole):
    allowed_roles: ClassVar[tuple[UserRole, ...]] = (UserRole.CUSTOMER,)

class IsDealership(HasRole):
    allowed_roles: ClassVar[tuple[UserRole, ...]] = (UserRole.DEALERSHIP,)

class IsSupplier(HasRole):
    allowed_roles: ClassVar[tuple[UserRole, ...]] = (UserRole.SUPPLIER,)

class IsSupplierOrDealership(HasRole):
    allowed_roles: ClassVar[tuple[UserRole, ...]] = (UserRole.SUPPLIER,UserRole.DEALERSHIP)

class IsCustomerOrDealership(HasRole):
    allowed_roles: ClassVar[tuple[UserRole, ...]] = (UserRole.CUSTOMER,UserRole.DEALERSHIP)

