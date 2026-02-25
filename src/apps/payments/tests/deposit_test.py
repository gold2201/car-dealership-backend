import pytest
from decimal import Decimal
from src.apps.payments.services.deposit_service import deposit
from src.apps.payments.models import Deposit
from src.apps.customers.tests.conftest import customer_user, user, api_client

@pytest.mark.django_db
class TestDepositService:

    def test_deposit_updates_balance_and_creates_deposit(self, customer_user):
        user = customer_user
        initial_balance = user.customer_profile.balance
        amount = Decimal("100.00")

        profile = deposit(user, amount)
        assert profile.balance == initial_balance + amount

        deposit_record = Deposit.objects.filter(user=user, amount=amount).first()
        assert deposit_record is not None

@pytest.mark.django_db
class TestDepositView:

    def test_deposit_view_success(self, customer_user, api_client):
        user = customer_user
        client = api_client(user)

        response = client.post("/api/payments/deposit/", {"amount": "150.00"})
        assert response.status_code == 200

        user.customer_profile.refresh_from_db()

        assert response.data["balance"] == user.customer_profile.balance

        deposit_record = Deposit.objects.filter(user=user, amount=Decimal("150.00")).first()
        assert deposit_record is not None

    def test_deposit_view_negative_amount(self, customer_user, api_client):
        user = customer_user
        client = api_client(user)

        response = client.post("/api/payments/deposit/", {"amount": "-50"})
        assert response.status_code == 400
        assert "Amount must be greater than zero" in str(response.data)

    def test_deposit_view_no_profile(self, user, api_client):
        client = api_client(user)

        response = client.post("/api/payments/deposit/", {"amount": "50"})
        assert response.status_code == 403
        assert "You do not have permission to perform this action." in str(response.data["detail"])