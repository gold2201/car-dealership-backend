from django.contrib import admin

from .models import CustomerDeal, SupplierDeal


@admin.register(SupplierDeal)
class SupplierDealAdmin(admin.ModelAdmin):
    list_display = ("id", "supplier", "dealership", "car_model", "quantity",
                    "price_per_unit", "total_amount", "status", "deal_date")
    list_filter = ("status", "deal_date")
    search_fields = ("supplier__name", "dealership__name")
    autocomplete_fields = ("supplier", "dealership", "car_model")

@admin.register(CustomerDeal)
class CustomerDealAdmin(admin.ModelAdmin):
    list_display = ("id", "dealership", "customer", "car_model", "quantity",
                    "price_per_unit", "total_amount", "status", "deal_date")
    list_filter = ("status", "deal_date")
    search_fields = ("dealership__name", "customer__user__email")
    autocomplete_fields = ("dealership", "customer", "car_model", "stock_item")
