from rest_framework import serializers

from src.apps.payments.models import Deposit


class DepositSerializerWrite(serializers.ModelSerializer):
    class Meta:
        model = Deposit
        fields = ("amount",)

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def create(self, validated_data):
        user = self.context["request"].user
        deposit = Deposit.objects.create(user=user, **validated_data)
        return deposit
