from decimal import Decimal

from django.db import models

from src.apps.core.models import BaseModel
from src.apps.users.models import User


class CustomerProfile(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="customer_profile")
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.user.email} profile"

class Offer(BaseModel):
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name="customer_offers")
    car_model = models.ForeignKey("catalog.CarModel", on_delete=models.CASCADE, related_name="customer_offers")
    deal = models.OneToOneField(
        "deals.CustomerDeal",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="offer",
    )
    max_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Offer from {self.customer.user.email} to buy {self.car_model} with a price of up to {self.max_price}$"
