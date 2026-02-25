from decimal import Decimal

from django.db import models
from django_countries.fields import CountryField

from src.apps.core.models import BaseModel
from src.apps.users.models import User


class SupplierProfile(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="supplier_profile")
    name = models.CharField(max_length=120)
    founded_year = models.PositiveSmallIntegerField(blank=True, null=True)
    country = CountryField()
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    def __str__(self):
        return self.name

class SupplierCarOffer(BaseModel):
    supplier = models.ForeignKey(SupplierProfile, on_delete=models.CASCADE, related_name="supplier_offer")
    car_model = models.ForeignKey("catalog.CarModel", on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_available = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.supplier.name} offers {self.car_model} for {self.price}$"


class SupplierStats(BaseModel):
    supplier = models.OneToOneField(SupplierProfile, on_delete=models.CASCADE,related_name="stats")
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_cars_sold = models.PositiveIntegerField(default=0)
    active_dealerships = models.PositiveIntegerField(default=0)
    best_dealership = models.ForeignKey(
        "dealerships.DealershipProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="best",
    )

    def __str__(self):
        return f"Stats for {self.supplier.name}"
