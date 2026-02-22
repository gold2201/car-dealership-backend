from django.contrib import admin

from .models import CarBrand, CarModel


class CarModelInline(admin.TabularInline):
    model = CarModel
    extra = 0
    fields = ("name", "year", "engine_type", "horse_power", "body_type")

@admin.register(CarBrand)
class CarBrandAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    search_fields = ("name",)
    inlines = (CarModelInline,)

@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "year", "engine_type", "horse_power", "body_type")
    list_filter = ("brand", "engine_type", "body_type", "year")
    search_fields = ("name", "brand__name")
    autocomplete_fields = ("brand",)

