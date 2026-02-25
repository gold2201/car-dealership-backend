from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from src.apps.users.models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "role", "is_staff", "is_active", "date_joined")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("email",)
    ordering = ("email",)
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "<PASSWORD>", "<PASSWORD>", "is_active", "is_staff")
        })
    )

