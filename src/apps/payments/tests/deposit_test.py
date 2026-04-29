import pytest
from decimal import Decimal
from src.apps.payments.services.deposit_service import deposit
from src.apps.payments.models import Deposit
from src.apps.customers.tests.conftest import customer_user, user, api_client, customer_profile, auth_api_client

@pytest.mark.django_db
class TestDepositService:

    def test_deposit_updates_balance_and_creates_deposit(self, customer_profile, customer_user):
        initial_balance = customer_profile.balance
        amount = Decimal("100.00")

        profile = deposit(customer_profile.user, amount)
        assert profile.balance == initial_balance + amount

        deposit_record = Deposit.objects.filter(user=customer_profile.user, amount=amount).first()
        assert deposit_record is not None

@pytest.mark.django_db
class TestDepositView:

    def test_deposit_view_success(self, customer_profile, customer_user, auth_api_client):
        client = auth_api_client(customer_user)

        response = client.post("/api/v1/payments/deposit/", {"amount": "150.00"})
        assert response.status_code == 200

        customer_profile.refresh_from_db()

        assert response.data["balance"] == customer_profile.balance

        deposit_record = Deposit.objects.filter(user=customer_profile.user, amount=Decimal("150.00")).first()
        assert deposit_record is not None

    def test_deposit_view_negative_amount(self, customer_profile, customer_user, auth_api_client):
        client = auth_api_client(customer_user)

        response = client.post("/api/v1/payments/deposit/", {"amount": "-50"})
        assert response.status_code == 400
        assert "Amount must be greater than zero" in str(response.data)

    def test_deposit_view_no_profile(self, user, api_client):
        response = api_client.post("/api/v1/payments/deposit/", {"amount": "50"})
        assert response.status_code == 401
