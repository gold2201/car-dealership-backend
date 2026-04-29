from src.apps.dealerships.services.pricing_service import calculate_preferred_quantity, get_final_price_with_promotions
from src.apps.dealerships.services.purchase_service import calculate_demand_for_model, calculate_order_quantity

class TestDemandCalculations:

    def test_demand_basic(self):

        result = calculate_demand_for_model(sold=30, stock=10, days=30)

        assert result["avg_daily_sales"] == 1
        assert result["avg_days_of_stock"] == 10

    def test_demand_zero_sales(self):
        result = calculate_demand_for_model(sold=0, stock=10, days=30)

        assert result["avg_daily_sales"] == 0
        assert result["avg_days_of_stock"] == float("inf")

    def test_order_quantity_needed(self):
        demand_data = {
            "avg_daily_sales": 2,
            "avg_days_of_stock": 1
        }

        result = calculate_order_quantity(demand_data, stock=2)

        assert result == 18

    def test_order_quantity_not_needed(self):
        demand_data = {
            "avg_daily_sales": 0,
            "avg_days_of_stock": 20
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
            "car_model": type("CarModel", (), {"id": 1, "brand_id": 1})
        })()

        promo_map = {
            (1,1,None): [Promotion()],
        }

        result = get_final_price_with_promotions(offer, promo_map, owner_id_attr="supplier_id", quantity=1)

        assert result == 80

    def test_price_with_bulk_discount(self):
        offer = type("Offer", (), {
            "price": 100,
            "supplier_id": 1,
            "car_model_id": 1,
            "car_model": type("CarModel", (), {"id": 1, "brand_id": 1})
        })()

        result = get_final_price_with_promotions(offer, promo_map={}, owner_id_attr="supplier_id", quantity=10)

        assert result == 95
