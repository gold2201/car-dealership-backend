from django.contrib import admin

from .models import (
    DealershipBestOffer,
    DealershipCarStock,
    DealershipPreferredCharacteristic,
    DealershipProfile,
)


class DealershipCarStockInline(admin.TabularInline):
    model = DealershipCarStock
    extra = 0
    autocomplete_fields = ("car_model",)

class DealershipPreferredCharacteristicInline(admin.TabularInline):
    model = DealershipPreferredCharacteristic
    extra = 0

class DealershipBestOfferInline(admin.TabularInline):
    model = DealershipBestOffer
    extra = 0
    autocomplete_fields = ("car_model", "supplier")

@admin.register(DealershipProfile)
class DealershipProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "balance", "is_active")
    list_filter = ("location", "is_active")
    search_fields = ("name","user__email")
    inlines = (
        DealershipCarStockInline,
        DealershipPreferredCharacteristicInline,
        DealershipBestOfferInline,
    )

@admin.register(DealershipCarStock)
class DealershipCarStockAdmin(admin.ModelAdmin):
    list_display = ("dealership", "car_model", "quantity_available", "price")
    list_filter = ("dealership", "car_model")
    search_fields = ("DealershipProfile__name","DealershipProfile__user__email")
    autocomplete_fields = ("dealership", "car_model")

@admin.register(DealershipPreferredCharacteristic)
class DealershipPreferredCharacteristicAdmin(admin.ModelAdmin):
    list_display = ("dealership", "engine_type", "body_type", "preferences")
    list_filter = ("engine_type", "body_type")
    autocomplete_fields = ("dealership",)

@admin.register(DealershipBestOffer)
class DealershipBestOfferAdmin(admin.ModelAdmin):
    list_display = ("dealership", "car_model", "supplier", "price")
    list_filter = ("dealership", "supplier")
    autocomplete_fields = ("dealership", "car_model", "supplier")

