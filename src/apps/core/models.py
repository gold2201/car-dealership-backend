from django.db import models


class BaseModel(models.Model):
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class BaseDeal(BaseModel):
    class Status(models.TextChoices):
        PENDING = "PENDING", "pending"
        CONFIRMED = "CONFIRMED", "confirmed"
        COMPLETED = "COMPLETED", "completed"
        CANCELED = "CANCELED", "canceled"

    car_model = models.ForeignKey("catalog.CarModel", on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price_per_unit = models.DecimalField(max_digits=12, decimal_places=2)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    deal_date = models.DateField()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.total_amount = self.price_per_unit * self.quantity
        super().save(*args, **kwargs)
