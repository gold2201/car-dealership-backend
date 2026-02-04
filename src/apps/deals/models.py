from django.db import models

from src.apps.core.models import BaseDeal
from src.apps.customers.models import CustomerProfile
from src.apps.dealerships.models import DealershipCarStock, DealershipProfile
from src.apps.suppliers.models import SupplierProfile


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
