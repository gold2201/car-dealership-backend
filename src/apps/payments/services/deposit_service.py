from django.db import transaction

from src.apps.payments.models import Deposit


def get_profile(user):
    for attr in ("customer_profile", "supplier_profile", "dealership_profile"):
        profile = getattr(user, attr, None)
        if profile:
            return profile
    return None

def deposit(user, amount):
    profile = get_profile(user)
    if not profile:
        raise ValueError("Profile not found")

    with transaction.atomic():
        profile = type(profile).objects.select_for_update().get(pk=profile.pk)
        profile.balance += amount
        profile.save()

        Deposit.objects.create(user=user, amount=amount)

    return profile
