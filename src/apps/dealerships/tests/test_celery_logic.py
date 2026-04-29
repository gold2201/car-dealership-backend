import pytest

from src.apps.dealerships.tasks import calculate_demand_for_model, calculate_order_quantity, \
    calculate_preferred_quantity, get_final_price_with_promotions

class TestDemandCalculations:

    def test_demand_basic(self):

        result = calculate_demand_for_model(sold=30, stock=10, days=30)

        assert result["daily_sales"] == 1
        assert result["days_of_stock"] == 10

    def test_demand_zero_sales(self):
        result = calculate_demand_for_model(sold=0, stock=10, days=30)

        assert result["daily_sales"] == 0
        assert result["days_of_stock"] == float("inf")

    def test_order_quantity_needed(self):
        demand_data = {
            "daily_sales": 2,
            "days_of_stock": 1
        }

        result = calculate_order_quantity(demand_data, stock=2)

        assert result == 18

    def test_order_quantity_not_needed(self):
        demand_data = {
            "daily_sales": 0,
            "days_of_stock": 20
        }

        result = calculate_order_quantity(demand_data, stock=20)

        assert result == 0

class TestPricingCalculations:
    def test_preferred_quantity(self):
        assert calculate_preferred_quantity(stock=5, min_required_stock=10) == 5
        assert calculate_preferred_quantity(stock=10, min_required_stock=10) == 0

    def test_price_with_discount(self):
        class Promotion:
            discount_percent = 20

        offer = type("Offer", (), {
            "price": 100,
            "supplier_id": 1,
            "car_model_id": 1,
            "car_model": type("Car", (), {"brand_id": 1})
        })()

        promo_map = {
            (1,1,None): [Promotion()],
        }

        result = get_final_price_with_promotions(offer, quantity=1, promo_map=promo_map)

        assert result == 80

    def test_price_with_bulk_discount(self):
        offer = type("Offer", (), {
            "price": 100,
            "supplier_id": 1,
            "car_model_id": 1,
            "car_model": type("Car", (), {"brand_id": 1})
        })()

        result = get_final_price_with_promotions(offer, quantity=10, promo_map={})

        assert result == 95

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

        from src.apps.dealerships.tasks import process_demand_models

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

        from src.apps.dealerships.tasks import process_demand_models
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

        from src.apps.dealerships.tasks import process_demand_models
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

        from src.apps.dealerships.tasks import process_demand_models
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

        from src.apps.dealerships.tasks import process_demand_models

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

        from src.apps.dealerships.tasks import process_preferred_models

        process_preferred_models(dealership, promo_map={})

        assert mock_create_purchase.called

        call_args = mock_create_purchase.call_args[1]

        assert call_args["reason"] == "preferred_model"
        assert call_args["supplier"] == supplier
        assert call_args["car_model"] == car_model