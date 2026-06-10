import pytest
from app import app, expenses


@pytest.fixture(autouse=True)
def clear_expenses():
    """Reset expenses before each test."""
    expenses.clear()
    yield
    expenses.clear()


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_get_expenses_empty(client):
    res = client.get("/expenses")
    assert res.status_code == 200
    assert res.json["expenses"] == []
    assert res.json["count"] == 0


def test_create_expense(client):
    res = client.post("/expenses", json={"description": "Lunch", "amount": 12.5, "category": "food"})
    assert res.status_code == 201
    assert res.json["description"] == "Lunch"
    assert res.json["settled"] is False


def test_create_expense_missing_description(client):
    res = client.post("/expenses", json={"amount": 10})
    assert res.status_code == 400


def test_create_expense_rejects_negative_amount(client):
    res = client.post("/expenses", json={"description": "Refund?", "amount": -50})
    assert res.status_code == 400  # Fails until Bug 1 is fixed


def test_get_expense_by_id(client):
    create = client.post("/expenses", json={"description": "Taxi", "amount": 20})
    expense_id = create.json["id"]
    res = client.get(f"/expenses/{expense_id}")
    assert res.status_code == 200
    assert res.json["id"] == expense_id


def test_update_expense_category(client):
    create = client.post("/expenses", json={"description": "Bus", "amount": 5})
    expense_id = create.json["id"]
    res = client.put(f"/expenses/{expense_id}", json={"category": "transport"})
    assert res.status_code == 200
    assert res.json["category"] == "transport"  # Fails until Bug 2 is fixed
    assert res.json["description"] == "Bus"      # description must NOT change


def test_delete_expense(client):
    create = client.post("/expenses", json={"description": "Delete me", "amount": 1})
    expense_id = create.json["id"]
    res = client.delete(f"/expenses/{expense_id}")
    assert res.status_code == 200


def test_filter_settled_expenses(client):
    client.post("/expenses", json={"description": "A", "amount": 10})
    create = client.post("/expenses", json={"description": "B", "amount": 20})
    expense_id = create.json["id"]
    client.patch(f"/expenses/{expense_id}/settle")

    res = client.get("/expenses?settled=true")
    assert res.status_code == 200
    assert all(e["settled"] is True for e in res.json["expenses"])


def test_stats_pending_amount(client):
    client.post("/expenses", json={"description": "A", "amount": 100})
    create = client.post("/expenses", json={"description": "B", "amount": 40})
    expense_id = create.json["id"]
    client.patch(f"/expenses/{expense_id}/settle")  # settle 40, leaving 100 pending

    res = client.get("/expenses/stats")
    assert res.status_code == 200
    assert res.json["total_amount"] == 140
    assert res.json["settled_amount"] == 40
    assert res.json["pending_amount"] == 100  # Fails until Bug 3 is fixed


# --- Feature tests: PATCH /expenses/<id>/settle (implement this endpoint) ---

def test_settle_expense(client):
    create = client.post("/expenses", json={"description": "Settle me", "amount": 30})
    expense_id = create.json["id"]
    res = client.patch(f"/expenses/{expense_id}/settle")
    assert res.status_code == 200
    assert res.json["settled"] is True


def test_settle_missing_expense(client):
    res = client.patch("/expenses/does-not-exist/settle")
    assert res.status_code == 404
