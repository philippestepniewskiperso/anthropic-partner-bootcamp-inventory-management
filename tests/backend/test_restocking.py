import json

import pytest
from datetime import date, timedelta

import main


@pytest.fixture(autouse=True)
def orders_file(tmp_path, monkeypatch):
    """Point persistence at a temp file so tests never touch server/data"""
    path = tmp_path / "submitted_orders.json"
    monkeypatch.setattr(main, "SUBMITTED_ORDERS_FILE", str(path))
    main.submitted_orders.clear()
    yield path
    main.submitted_orders.clear()


class TestRestockRecommendations:
    def test_zero_budget_returns_nothing(self, client):
        data = client.get("/api/restocking/recommendations?budget=0").json()
        assert data["items"] == []
        assert data["total_cost"] == 0

    def test_total_never_exceeds_budget(self, client):
        for budget in (500, 5000, 20000, 100000):
            data = client.get(f"/api/restocking/recommendations?budget={budget}").json()
            assert data["total_cost"] <= budget
            assert data["remaining"] == pytest.approx(budget - data["total_cost"], abs=0.01)

    def test_increasing_trends_first(self, client):
        items = client.get("/api/restocking/recommendations?budget=100000").json()["items"]
        trends = [i["trend"] for i in items]
        assert trends == sorted(trends, key=lambda t: t != "increasing")

    def test_negative_budget_rejected(self, client):
        assert client.get("/api/restocking/recommendations?budget=-1").status_code == 400


class TestRestockOrders:
    def test_place_order_uses_longest_lead_time(self, client):
        payload = {"items": [{"sku": "WDG-001", "quantity": 10}, {"sku": "CTL-330", "quantity": 2}], "budget": 5000}
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 201
        order = response.json()
        assert order["lead_time_days"] == 18
        assert order["total_cost"] == pytest.approx(10 * 12.5 + 2 * 96.0)
        assert order["expected_delivery"] == (date.today() + timedelta(days=18)).isoformat()

    def test_order_appears_in_submitted_list(self, client):
        client.post("/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 1}], "budget": 100})
        orders = client.get("/api/orders/submitted").json()
        assert len(orders) == 1
        assert orders[0]["items"][0]["sku"] == "WDG-001"

    def test_over_budget_rejected(self, client):
        r = client.post("/api/restocking/orders", json={"items": [{"sku": "MTR-304", "quantity": 10}], "budget": 100})
        assert r.status_code == 400

    def test_empty_order_rejected(self, client):
        assert client.post("/api/restocking/orders", json={"items": [], "budget": 100}).status_code == 400

    def test_unknown_sku_rejected(self, client):
        r = client.post("/api/restocking/orders", json={"items": [{"sku": "NOPE", "quantity": 1}], "budget": 100})
        assert r.status_code == 400

    def test_non_positive_quantity_rejected(self, client):
        r = client.post("/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 0}], "budget": 100})
        assert r.status_code == 400


class TestRestockPersistence:
    def test_order_written_to_file(self, client, orders_file):
        client.post("/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 2}], "budget": 100})
        saved = json.loads(orders_file.read_text())
        assert len(saved) == 1
        assert saved[0]["items"][0]["quantity"] == 2

    def test_orders_reloaded_from_file(self, client, orders_file):
        client.post("/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 1}], "budget": 100})
        assert main.load_submitted_orders(str(orders_file)) == main.submitted_orders

    def test_missing_file_loads_empty(self, tmp_path):
        assert main.load_submitted_orders(str(tmp_path / "absent.json")) == []

    def test_ids_continue_after_reload(self, client, orders_file):
        client.post("/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 1}], "budget": 100})
        reloaded = main.load_submitted_orders(str(orders_file))
        main.submitted_orders[:] = reloaded
        r = client.post("/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 1}], "budget": 100})
        assert r.json()["order_number"].endswith("-0002")

    def test_failed_write_does_not_record_order(self, client, monkeypatch):
        def boom(path, data):
            raise OSError("disk full")
        monkeypatch.setattr(main, "save_submitted_orders", boom)
        with pytest.raises(OSError):
            client.post("/api/restocking/orders", json={"items": [{"sku": "WDG-001", "quantity": 1}], "budget": 100})
        assert main.submitted_orders == []
