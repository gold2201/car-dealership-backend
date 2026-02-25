from django.contrib import admin

from .models import Promotion


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ("name", "promotion_type", "owner", "discount_percent",
                    "start_date", "end_date")
    list_filter = ("promotion_type", "start_date", "end_date")
    search_fields = ("name", "description")
    fields = ("promotion_type", "owner_type", "owner_id", "name", "description",
              "discount_percent", "start_date", "end_date", "car_model", "car_brand")
