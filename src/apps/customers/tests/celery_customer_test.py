from datetime import date

import pytest
from unittest.mock import patch, MagicMock

from src.apps.customers.services.customer_purchase_service import process_offer
from src.apps.dealerships.tests.conftest import dealership_factory
from src.apps.deals.models import CustomerDeal


class TestProcessOffer:

    @pytest.mark.django_db
    def test_offer_already_processed_completed_deal(self, customer_offer, dealership_factory):

        dealership = dealership_factory()

        deal = CustomerDeal.objects.create(
            customer=customer_offer.customer,
            dealership=dealership,
            car_model=customer_offer.car_model,
            status=CustomerDeal.Status.COMPLETED,
            price_per_unit=1000,
            quantity=1,
            deal_date=date.today()
        )

        customer_offer.deal = deal
        customer_offer.save()

        with patch("src.apps.customers.services.customer_purchase_service.logger") as logger_mock:
            result = process_offer(customer_offer.id)

        assert logger_mock.info.called
        args, _ = logger_mock.info.call_args
        assert f"Offer {customer_offer.id} skipped: deal already processed" in args[0]
        assert result is None

    @pytest.mark.django_db
    def test_offer_already_processed_canceled_deal(self, customer_offer):
        fake_deal = MagicMock()
        fake_deal.status = CustomerDeal.Status.CANCELED

        fake_offer = MagicMock()
        fake_offer.id = customer_offer.id
        fake_offer.deal = fake_deal

        mock_queryset = MagicMock()
        mock_queryset.select_for_update.return_value = mock_queryset
        mock_queryset.select_related.return_value = mock_queryset
        mock_queryset.get.return_value = fake_offer

        with patch(
                "src.apps.customers.services.customer_purchase_service.Offer.objects",
                mock_queryset
        ), patch(
            "src.apps.customers.services.customer_purchase_service.logger"
        ) as logger_mock:
            result = process_offer(customer_offer.id)

        logger_mock.info.assert_called_once()
        assert "already processed" in logger_mock.info.call_args[0][0]
        assert result is None

    @pytest.mark.django_db
    def test_offer_with_pending_deal_proceeds(self, customer_offer, car_model, customer_profile):
        fake_deal = MagicMock()
        fake_deal.status = CustomerDeal.Status.PENDING

        fake_offer = MagicMock()
        fake_offer.id = customer_offer.id
        fake_offer.deal = fake_deal
        fake_offer.car_model = car_model
        fake_offer.max_price = 9999
        fake_offer.customer = customer_profile

        mock_queryset = MagicMock()
        mock_queryset.select_for_update.return_value = mock_queryset
        mock_queryset.select_related.return_value = mock_queryset
        mock_queryset.get.return_value = fake_offer

        fake_dealership = MagicMock()
        fake_dealership.id = 1
        fake_dealership.name = "Dealer A"

        fake_stock = MagicMock()
        fake_stock.car_model = car_model
        fake_stock.price = 100
        fake_stock.dealership = fake_dealership

        fake_best_offer = {
            "owner": fake_dealership,
            "object": fake_stock,
            "final_price": 80
        }

        fake_new_deal = MagicMock()
        fake_new_deal.id = 100

        with patch(
                "src.apps.customers.services.customer_purchase_service.Offer.objects",
                mock_queryset
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_available_dealership_stocks",
            return_value=[fake_stock]
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_active_promotions_map",
            return_value={}
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_best_offer",
            return_value=fake_best_offer
        ), patch(
            "src.apps.customers.services.customer_purchase_service.create_customer_deal",
            return_value=fake_new_deal
        ) as create_deal_mock:
            result = process_offer(customer_offer.id)

            create_deal_mock.assert_called_once_with(fake_offer, fake_best_offer)
            fake_offer.save.assert_called_once_with(update_fields=["deal"])
            assert fake_offer.deal == fake_new_deal
            assert result == fake_new_deal

    @pytest.mark.django_db
    def test_offer_without_deal_proceeds(self, customer_offer):
        fake_offer = MagicMock()
        fake_offer.id = customer_offer.id
        fake_offer.deal = None

        mock_queryset = MagicMock()
        mock_queryset.select_for_update.return_value = mock_queryset
        mock_queryset.select_related.return_value = mock_queryset
        mock_queryset.get.return_value = fake_offer

        with patch(
                "src.apps.customers.services.customer_purchase_service.Offer.objects",
                mock_queryset
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_available_dealership_stocks",
            return_value=[]
        ), patch(
            "src.apps.customers.services.customer_purchase_service.mark_offer_failed"
        ) as fail_mock:
            process_offer(customer_offer.id)

            fail_mock.assert_called_once_with(fake_offer, "No dealership stocks found")

    @pytest.mark.django_db
    def test_no_stocks_available(self, customer_offer):
        fake_offer = MagicMock()
        fake_offer.id = customer_offer.id
        fake_offer.deal = None

        mock_queryset = MagicMock()
        mock_queryset.select_for_update.return_value = mock_queryset
        mock_queryset.select_related.return_value = mock_queryset
        mock_queryset.get.return_value = fake_offer

        with patch(
                "src.apps.customers.services.customer_purchase_service.Offer.objects",
                mock_queryset
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_available_dealership_stocks",
            return_value=[]
        ), patch(
            "src.apps.customers.services.customer_purchase_service.mark_offer_failed"
        ) as fail_mock:
            process_offer(customer_offer.id)

            fail_mock.assert_called_once_with(fake_offer, "No dealership stocks found")

    @pytest.mark.django_db
    def test_no_best_offer_found(self, customer_offer, car_model):
        fake_offer = MagicMock()
        fake_offer.id = customer_offer.id
        fake_offer.car_model = car_model
        fake_offer.deal = None

        mock_queryset = MagicMock()
        mock_queryset.select_for_update.return_value = mock_queryset
        mock_queryset.select_related.return_value = mock_queryset
        mock_queryset.get.return_value = fake_offer

        fake_stock = MagicMock()
        fake_stock.car_model = car_model
        fake_stock.price = 100

        with patch(
                "src.apps.customers.services.customer_purchase_service.Offer.objects",
                mock_queryset
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_available_dealership_stocks",
            return_value=[fake_stock]
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_active_promotions_map",
            return_value={}
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_best_offer",
            return_value=None
        ), patch(
            "src.apps.customers.services.customer_purchase_service.mark_offer_failed"
        ) as fail_mock, patch(
            "src.apps.customers.services.customer_purchase_service.logger"
        ):
            process_offer(customer_offer.id)

            fail_mock.assert_called_once_with(fake_offer, "No suitable dealership")

    @pytest.mark.django_db
    def test_success_flow_creates_deal(self, customer_offer, car_model, customer_profile):
        fake_offer = MagicMock()
        fake_offer.id = customer_offer.id
        fake_offer.car_model = car_model
        fake_offer.max_price = 9999
        fake_offer.customer = customer_profile
        fake_offer.deal = None

        mock_queryset = MagicMock()
        mock_queryset.select_for_update.return_value = mock_queryset
        mock_queryset.select_related.return_value = mock_queryset
        mock_queryset.get.return_value = fake_offer

        fake_dealership = MagicMock()
        fake_dealership.id = 1
        fake_dealership.name = "Dealer A"

        fake_stock = MagicMock()
        fake_stock.car_model = car_model
        fake_stock.price = 100
        fake_stock.dealership = fake_dealership

        fake_best_offer = {
            "owner": fake_dealership,
            "object": fake_stock,
            "final_price": 80
        }

        fake_deal = MagicMock()
        fake_deal.id = 100
        fake_deal.status = CustomerDeal.Status.COMPLETED

        with patch(
                "src.apps.customers.services.customer_purchase_service.Offer.objects",
                mock_queryset
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_available_dealership_stocks",
            return_value=[fake_stock]
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_active_promotions_map",
            return_value={}
        ), patch(
            "src.apps.customers.services.customer_purchase_service.get_best_offer",
            return_value=fake_best_offer
        ), patch(
            "src.apps.customers.services.customer_purchase_service.create_customer_deal",
            return_value=fake_deal
        ) as create_deal_mock, patch(
            "src.apps.customers.services.customer_purchase_service.logger"
        ):
            result = process_offer(customer_offer.id)

            create_deal_mock.assert_called_once_with(fake_offer, fake_best_offer)
            fake_offer.save.assert_called_once_with(update_fields=["deal"])
            assert fake_offer.deal == fake_deal
            assert result == fake_deal

    @pytest.mark.django_db
    def test_mark_offer_failed_without_deal(self):
        fake_offer = MagicMock()
        fake_offer.id = 1
        fake_offer.deal = None

        with patch(
                "src.apps.customers.services.customer_purchase_service.logger"
        ):
            from src.apps.customers.services.customer_purchase_service import mark_offer_failed
            mark_offer_failed(fake_offer, "Test failure")

            assert fake_offer.deal is None
