from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models

from src.apps.core.models import BaseModel


class Promotion(BaseModel):
    class PromotionType(models.TextChoices):
        SUPPLIER = "SUPPLIER", "supplier"
        DEALERSHIP = "DEALERSHIP", "dealership"

    owner_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    owner_id = models.PositiveIntegerField()
    owner = GenericForeignKey("owner_type", "owner_id")

    promotion_type = models.CharField(max_length=20, choices=PromotionType.choices)

    name = models.CharField(max_length=100)
    description = models.TextField()
    discount_percent = models.PositiveSmallIntegerField()
    start_date = models.DateField()
    end_date = models.DateField()

    car_model = models.ForeignKey("catalog.CarModel", on_delete=models.CASCADE, null=True, blank=True)
    car_brand = models.ForeignKey("catalog.CarBrand", on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        if self.car_model:
            target = f"{self.car_model.brand.name} {self.car_model.name}"
        elif self.car_brand:
            target = f"{self.car_brand.name} brand"
        else:
            target = "all cars"
        return f"{self.discount_percent}% off on {target} by {self.owner_type.name}"
