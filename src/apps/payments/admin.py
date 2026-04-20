from django.contrib import admin

from .models import Deposit


@admin.register(Deposit)
class DepositAdmin(admin.ModelAdmin):
    list_display = ("user", "amount", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__email",)
