from django.contrib import admin

from .models import CustomerProfile, Offer


class OfferInline(admin.TabularInline):
    model = Offer
    extra = 0
    autocomplete_fields = ("car_model",)

@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "first_name", "last_name", "phone_number", "balance", "is_active")
    list_filter = ("is_active",)
    search_fields = ("user__email", "first_name", "last_name", "phone_number")
    inlines = (OfferInline,)

@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ("customer", "car_model", "max_price", "created_at")
    list_filter = ("customer", "car_model")
    autocomplete_fields = ("customer", "car_model")
