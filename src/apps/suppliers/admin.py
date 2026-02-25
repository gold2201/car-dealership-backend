from django.contrib import admin

from src.apps.suppliers.models import SupplierCarOffer, SupplierProfile


class SupplierCarOfferInline(admin.TabularInline):
    model = SupplierCarOffer
    extra = 0
    fields = ("car_model", "price", "quantity_available")
    autocomplete_fields = ("car_model",)

@admin.register(SupplierProfile)
class SupplierProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "founded_year", "country", "balance", "is_active")
    list_filter = ("country","is_active")
    search_fields = ("name",)
    inlines = (SupplierCarOfferInline,)

@admin.register(SupplierCarOffer)
class SupplierCarOfferAdmin(admin.ModelAdmin):
    list_display = ("supplier", "car_model", "price", "quantity_available")
    list_filter = ("supplier", "car_model")
    search_fields = ("supplier__name", "car_model__name")
    autocomplete_fields = ("supplier", "car_model")




