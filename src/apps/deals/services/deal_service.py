import logging

from django.db import transaction
from rest_framework.exceptions import ValidationError

from src.apps.deals.exceptions import DealValidationError
from src.apps.deals.models import SupplierDeal

logger = logging.getLogger(__name__)


def get_stock_item(deal_class, target_entity, car_model):
    if deal_class == SupplierDeal:
        try:
            return target_entity.supplier_offer.select_for_update().get(car_model=car_model)
        except target_entity.supplier_offer.model.DoesNotExist as e:
            raise ValidationError("Stock item not found.") from e

    try:
        return target_entity.car_stock.select_for_update().get(car_model=car_model)
    except target_entity.car_stock.model.DoesNotExist as e:
        raise ValidationError("Stock item not found.") from e

def validate_deal(quantity, stock_item, source_entity):
    if stock_item.quantity_available < quantity:
        logger.warning(
            "Not enough stock | stock_item_id=%s available=%s requested=%s",
            stock_item.id,
            stock_item.quantity_available,
            quantity,
        )
        raise DealValidationError("Not enough stock available.")

    total_amount = quantity * stock_item.price

    if hasattr(source_entity, "balance") and source_entity.balance < total_amount:
        logger.warning(
            "Insufficient balance | entity_id=%s balance=%s required=%s",
            getattr(source_entity, "id", None),
            source_entity.balance,
            total_amount,
        )
        raise DealValidationError("Insufficient balance.")

    return total_amount


def prepare_deal_data(deal_class, source_entity, target_entity, stock_item, validated_data):
    deal_data = {
        "car_model": validated_data["car_model"],
        "quantity": validated_data["quantity"],
        "price_per_unit": validated_data.get("price_per_unit", stock_item.price),
        "deal_date": validated_data["deal_date"],
        "status": deal_class.Status.COMPLETED
    }

    if deal_class == SupplierDeal:
        deal_data.update({
            "supplier": target_entity,
            "dealership": source_entity
        })
    else:
        deal_data.update({
            "customer": source_entity,
            "stock_item": stock_item,
            "dealership": target_entity
        })

    return deal_data


def update_balances(source_entity, target_entity, total_amount):
    if hasattr(source_entity, "balance"):
        source_entity.balance -= total_amount
        source_entity.save(update_fields=["balance"])

    if hasattr(target_entity, "balance"):
        target_entity.balance += total_amount
        target_entity.save(update_fields=["balance"])


def deal_service(deal_class, source_entity, target_entity, validated_data):
    quantity = validated_data.get("quantity")
    car_model = validated_data.get("car_model")

    with transaction.atomic():
        stock_item = get_stock_item(deal_class, target_entity, car_model)

        total_amount = validate_deal(quantity, stock_item, source_entity)

        deal_data = prepare_deal_data(
            deal_class, source_entity, target_entity,
            stock_item, validated_data
        )

        deal = deal_class.objects.create(**deal_data)

        update_balances(source_entity, target_entity, total_amount)

        stock_item.quantity_available -= quantity
        stock_item.save(update_fields=["quantity_available"])

    return deal
