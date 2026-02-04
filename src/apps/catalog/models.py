from django.db import models

from src.apps.core.models import BaseModel


class EngineType(models.TextChoices):
    DIESEL = "DIESEL", "Diesel"
    PETROL = "PETROL", "Petrol"
    ELECTRIC = "ELECTRIC", "Electric"
    HYBRID = "HYBRID", "Hybrid"


class BodyType(models.TextChoices):
    SEDAN = "SEDAN", "Sedan"
    SUV = "SUV", "SUV"
    HATCHBACK = "HATCHBACK", "Hatchback"
    COUPE = "COUPE", "Coupe"

class CarBrand(BaseModel):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class CarModel(BaseModel):
    brand = models.ForeignKey(CarBrand, on_delete=models.CASCADE, related_name="models")
    name = models.CharField(max_length=50)
    year = models.DateField()
    engine_type = models.CharField(max_length=10, choices=EngineType.choices)
    horse_power = models.PositiveSmallIntegerField()
    body_type = models.CharField(max_length=10, choices=BodyType.choices)

    def __str__(self):
        return f"{self.brand.name} {self.name} ({self.year})"
