import pytest

from src.apps.dealerships.models import DealershipBestOffer
from src.apps.dealerships.services.supplier_selection_service import update_best_offer, update_dealerships_best_offers

@pytest.mark.django_db
class TestDealershipPurchaseLogic:
    def test_purchase_when_low_stock(
            self,
            dealership_factory,
            customer_factory,
            supplier_factory,
            car_model_factory,
            customer_deal_factory,
            stock_factory,
            supplier_offer_factory,
            mock_create_purchase,
            completed_deal_status
    ):
        customer = customer_factory()
        supplier = supplier_factory()
        dealership = dealership_factory()
        car_model = car_model_factory()

        customer_deal_factory(
            car_model=car_model,
            quantity=30,
            price_per_unit=20000,
            status=completed_deal_status,
            dealership=dealership,
            customer=customer,
            stock_item=None
        )

        stock_factory(
            dealership=dealership,
            car_model=car_model,
            quantity_available=2,
            price=20000
        )

        supplier_offer_factory(
            supplier=supplier,
            car_model=car_model,
            price=15000,
            quantity_available=100
        )

        from src.apps.dealerships.tasks.purchase_task import process_demand_models

        process_demand_models(dealership, promo_map={})

        assert mock_create_purchase.called
        call_args = mock_create_purchase.call_args[1]
        assert call_args["quantity"] == 8
        assert call_args["reason"] == "low_stock_demand"

    def test_no_purchase_when_no_sales(
            self,
            dealership_factory,
            supplier_factory,
            car_model_factory,
            stock_factory,
            supplier_offer_factory,
            mock_create_purchase,
    ):
        dealership = dealership_factory()
        supplier = supplier_factory()
        car_model = car_model_factory()

        stock_factory(dealership=dealership, car_model=car_model, quantity_available=1)
        supplier_offer_factory(supplier=supplier, car_model=car_model, quantity_available=100)

        from src.apps.dealerships.tasks.purchase_task import process_demand_models
        process_demand_models(dealership, promo_map={})

        assert not mock_create_purchase.called

    def test_no_purchase_when_enough_stock(
            self,
            dealership_factory,
            customer_factory,
            supplier_factory,
            car_model_factory,
            customer_deal_factory,
            stock_factory,
            supplier_offer_factory,
            mock_create_purchase,
            completed_deal_status
    ):
        dealership = dealership_factory()
        customer = customer_factory()
        supplier = supplier_factory()
        car_model = car_model_factory()

        customer_deal_factory(
            dealership=dealership,
            customer=customer,
            car_model=car_model,
            quantity=5,
            status=completed_deal_status
        )

        stock_factory(
            dealership=dealership,
            car_model=car_model,
            quantity_available=100
        )

        supplier_offer_factory(
            supplier=supplier,
            car_model=car_model,
            quantity_available=100
        )

        from src.apps.dealerships.tasks.purchase_task import process_demand_models
        process_demand_models(dealership, promo_map={})

        assert not mock_create_purchase.called

    def test_choose_cheapest_supplier(
            self,
            dealership_factory,
            customer_factory,
            supplier_factory,
            car_model_factory,
            customer_deal_factory,
            stock_factory,
            supplier_offer_factory,
            mock_create_purchase,
            completed_deal_status
    ):
        dealership = dealership_factory()
        customer = customer_factory()
        supplier1 = supplier_factory()
        car_model = car_model_factory()

        customer_deal_factory(
            dealership=dealership,
            customer=customer,
            car_model=car_model,
            quantity=30,
            status=completed_deal_status
        )

        stock_factory(dealership=dealership, car_model=car_model, quantity_available=1)

        cheap = supplier_offer_factory(supplier=supplier1, car_model=car_model, price=100)

        from src.apps.dealerships.tasks.purchase_task import process_demand_models
        process_demand_models(dealership, promo_map={})

        call_args = mock_create_purchase.call_args[1]
        assert call_args["supplier"] == cheap.supplier

    def test_promotion_affects_supplier_choice(
            self,
            dealership_factory,
            customer_factory,
            supplier_factory,
            car_model_factory,
            customer_deal_factory,
            stock_factory,
            supplier_offer_factory,
            promotion_factory,
            mock_create_purchase,
            completed_deal_status
    ):
        dealership = dealership_factory()
        customer = customer_factory()
        supplier1 = supplier_factory()
        supplier2 = supplier_factory()
        car_model = car_model_factory()

        customer_deal_factory(
            dealership=dealership,
            customer=customer,
            car_model=car_model,
            quantity=30,
            status=completed_deal_status
        )

        stock_factory(
            dealership=dealership,
            car_model=car_model,
            quantity_available=1
        )

        supplier_offer_factory(
            supplier=supplier1,
            car_model=car_model,
            price=100,
            quantity_available=100
        )

        supplier_offer_factory(
            supplier=supplier2,
            car_model=car_model,
            price=120,
            quantity_available=100
        )

        promo = promotion_factory(
            owner=supplier2,
            car_model=car_model,
            discount_percent=50
        )

        promo_map = {
            (supplier2.id, car_model.id, None): [promo]
        }

        from src.apps.dealerships.tasks.purchase_task import process_demand_models

        process_demand_models(dealership, promo_map=promo_map)

        assert mock_create_purchase.called

        call_args = mock_create_purchase.call_args[1]

        assert call_args["supplier"] == supplier2

    def test_purchase_preferred_model(
            self,
            dealership_factory,
            supplier_factory,
            car_model_factory,
            supplier_offer_factory,
            preferred_characteristic_factory,
            mock_create_purchase
    ):
        dealership = dealership_factory()
        supplier = supplier_factory()
        car_model = car_model_factory()

        preferred_characteristic_factory(
            dealership=dealership,
            engine_type=car_model.engine_type,
            body_type=car_model.body_type
        )

        supplier_offer_factory(
            supplier=supplier,
            car_model=car_model,
            quantity_available=100,
            price=100
        )

        from src.apps.dealerships.tasks.purchase_task import process_preferred_models

        process_preferred_models(dealership, promo_map={})

        assert mock_create_purchase.called

        call_args = mock_create_purchase.call_args[1]

        assert call_args["reason"] == "preferred_model"
        assert call_args["supplier"] == supplier
        assert call_args["car_model"] == car_model

@pytest.mark.django_db
class TestUpdateBestOfferForDealershipLogic:
    def test_update_best_offer_creates_record(
        self,
        dealership_factory,
        car_model_factory,
        supplier_factory,
        caplog,
    ):
        dealership = dealership_factory()
        car_model = car_model_factory()
        supplier = supplier_factory()

        with caplog.at_level("INFO"):
            update_best_offer(
                dealership=dealership,
                car_model=car_model,
                supplier=supplier,
                price=10000,
            )

        obj = DealershipBestOffer.objects.get(
            dealership=dealership,
            car_model=car_model,
        )

        assert obj.supplier == supplier
        assert obj.price == 10000
        assert "Best supplier created" in caplog.text

    def test_update_best_offer_updates_existing_record(
        self,
        dealership_factory,
        car_model_factory,
        supplier_factory,
        caplog,
    ):
        dealership = dealership_factory()
        car_model = car_model_factory()
        old_supplier = supplier_factory()
        new_supplier = supplier_factory()

        DealershipBestOffer.objects.create(
            dealership=dealership,
            car_model=car_model,
            supplier=old_supplier,
            price=12000,
        )

        with caplog.at_level("INFO"):
            update_best_offer(
                dealership=dealership,
                car_model=car_model,
                supplier=new_supplier,
                price=10000,
            )

        obj = DealershipBestOffer.objects.get(
            dealership=dealership,
            car_model=car_model,
        )

        assert obj.supplier == new_supplier
        assert obj.price == 10000
        assert "Best supplier updated" in caplog.text

    def test_update_best_offer_does_not_change_when_same_data(
        self,
        dealership_factory,
        car_model_factory,
        supplier_factory,
        caplog,
    ):
        dealership = dealership_factory()
        car_model = car_model_factory()
        supplier = supplier_factory()

        DealershipBestOffer.objects.create(
            dealership=dealership,
            car_model=car_model,
            supplier=supplier,
            price=10000,
        )

        with caplog.at_level("INFO"):
            update_best_offer(
                dealership=dealership,
                car_model=car_model,
                supplier=supplier,
                price=10000,
            )

        assert DealershipBestOffer.objects.filter(
            dealership=dealership,
            car_model=car_model,
        ).count() == 1

        assert "Best supplier updated" not in caplog.text
        assert "Best supplier created" not in caplog.text

    def test_update_dealerships_best_offers_deletes_record_when_no_supplier(
        self,
        dealership_factory,
        car_model_factory,
        stock_factory,
        supplier_factory,
        mocker,
        caplog,
    ):
        dealership = dealership_factory()
        car_model = car_model_factory()
        stock_factory(dealership=dealership, car_model=car_model)

        DealershipBestOffer.objects.create(
            dealership=dealership,
            car_model=car_model,
            supplier=supplier_factory(),
            price=10000,
        )

        mocker.patch(
            "src.apps.dealerships.services.pricing_service.get_best_supplier_for_car",
            return_value=None,
        )

        with caplog.at_level("INFO"):
            update_dealerships_best_offers(dealership, promo_map={})

        assert not DealershipBestOffer.objects.filter(
            dealership=dealership,
            car_model=car_model,
        ).exists()

    def test_update_dealerships_best_offers_creates_or_updates_offer(
            self,
            dealership_factory,
            car_model_factory,
            stock_factory,
            supplier_factory,
            mocker,
    ):
        dealership = dealership_factory()
        car_model = car_model_factory()
        supplier = supplier_factory()

        stock_factory(dealership=dealership, car_model=car_model)

        mocker.patch(
            "src.apps.dealerships.services.supplier_selection_service.get_best_supplier_for_car",
            return_value={
                "supplier": supplier,
                "final_price": 9000,
            },
        )

        update_dealerships_best_offers(dealership, promo_map={})

        obj = DealershipBestOffer.objects.get(
            dealership=dealership,
            car_model=car_model,
        )

        assert obj.supplier == supplier
        assert obj.price == 9000

    def test_update_best_suppliers_task_calls_update_for_each_active_dealership(
            self,
            dealership_factory,
            mocker,
    ):
        from src.apps.dealerships.tasks.supplier_task import update_best_suppliers_task

        active_1 = dealership_factory(is_active=True)
        active_2 = dealership_factory(is_active=True)
        dealership_factory(is_active=False)

        mock_update = mocker.patch(
            "src.apps.dealerships.tasks.supplier_task.update_dealerships_best_offers"
        )
        mocker.patch(
            "src.apps.dealerships.tasks.supplier_task.get_active_promotions_map",
            return_value={}
        )

        update_best_suppliers_task()

        assert mock_update.call_count == 2
        assert mock_update.call_args_list[0].args[0] in [active_1, active_2]
        assert mock_update.call_args_list[1].args[0] in [active_1, active_2]