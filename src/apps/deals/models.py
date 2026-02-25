from django.db import models

from src.apps.core.models import BaseModel
from src.apps.customers.models import CustomerProfile
from src.apps.dealerships.models import DealershipCarStock, DealershipProfile
from src.apps.suppliers.models import SupplierProfile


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

class SupplierDeal(BaseDeal):
    supplier = models.ForeignKey(SupplierProfile, on_delete=models.CASCADE, related_name="supplier_sells")
    dealership = models.ForeignKey(DealershipProfile, on_delete=models.CASCADE, related_name="dealership_purchase")

    def __str__(self):
        return f"Supply: {self.supplier.name} to {self.dealership.name}"

class CustomerDeal(BaseDeal):
    dealership = models.ForeignKey(DealershipProfile, on_delete=models.CASCADE, related_name="dealership_sells")
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name="customer_purchase")
    stock_item = models.ForeignKey(DealershipCarStock, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"Sale: {self.dealership.name} to {self.customer.user.email}"
