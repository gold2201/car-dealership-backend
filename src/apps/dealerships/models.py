from decimal import Decimal

from django.db import models
from django_countries.fields import CountryField

from src.apps.catalog.models import BodyType, EngineType
from src.apps.core.models import BaseModel
from src.apps.users.models import User


class DealershipProfile(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="dealership_profile")
    name = models.CharField(max_length=50)
    location = CountryField()
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    def __str__(self):
        return self.name

class DealershipCarStock(BaseModel):
    dealership = models.ForeignKey(DealershipProfile, on_delete=models.CASCADE, related_name="car_stock")
    car_model = models.ForeignKey("catalog.CarModel", on_delete=models.CASCADE)
    quantity_available = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.dealership.name} has {self.quantity_available} {self.car_model}"

class DealershipPreferredCharacteristic(BaseModel):
    dealership = models.ForeignKey(DealershipProfile, on_delete=models.CASCADE, related_name="preferred_characteristic")
    engine_type = models.CharField(max_length=10, choices=EngineType.choices)
    body_type = models.CharField(max_length=10, choices=BodyType.choices)
    preferences  = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Preferences for {self.dealership.name}"

class DealershipBestOffer(BaseModel):
    dealership = models.ForeignKey(DealershipProfile, on_delete=models.CASCADE, related_name="best_suppliers_offer")
    car_model = models.ForeignKey("catalog.CarModel", on_delete=models.CASCADE)
    supplier = models.ForeignKey("suppliers.SupplierProfile", on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.supplier.name} has best offer on {self.dealership.name}"

class DealershipCustomerStat(BaseModel):
    dealership = models.ForeignKey(DealershipProfile, on_delete=models.CASCADE, related_name="customer_stat")
    customer = models.ForeignKey("customers.CustomerProfile", on_delete=models.CASCADE)
    purchases_count = models.PositiveIntegerField(default=0)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    last_purchase_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.customer.first_name} has {self.total_spent}"


class DealershipStats(BaseModel):
    dealership = models.OneToOneField(DealershipProfile,on_delete=models.CASCADE, related_name="stats")
    total_revenue = models.DecimalField(max_digits=12,decimal_places=2,default=Decimal("0.00"))
    total_cars_sold = models.PositiveIntegerField(default=0)
    total_spent_on_suppliers = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_cars_bought_from_suppliers = models.PositiveIntegerField(default=0)
    net_profit = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"),)

    def __str__(self):
        return f"Stats for {self.dealership.name}"

