from flask import Flask, jsonify, request
from datetime import datetime
import uuid

app = Flask(__name__)

# In-memory "database"
expenses = {}

VALID_CATEGORIES = ["food", "transport", "utilities", "entertainment", "other"]


def create_expense(description, amount, category="other"):
    """Create a new expense record."""
    expense_id = str(uuid.uuid4())
    expense = {
        "id": expense_id,
        "description": description,
        "amount": amount,
        "category": category,
        "settled": False,
        "created_at": datetime.utcnow().isoformat(),
    }
    expenses[expense_id] = expense
    return expense


def filter_expenses(settled=None):
    if settled is None:
        return list(expenses.values())
    return [e for e in expenses.values() if e["settled"] == settled]


@app.route("/expenses", methods=["GET"])
def get_expenses():
    """Get all expenses. Optional: ?settled=true|false"""
    settled_param = request.args.get("settled")
    if settled_param is not None:
        if settled_param.lower() not in ("true", "false"):
            return jsonify({"error": "settled must be 'true' or 'false'"}), 400
        flag = settled_param.lower() == "true"
        result = filter_expenses(settled=flag)
    else:
        result = filter_expenses()
    return jsonify({"expenses": result, "count": len(result)}), 200


@app.route("/expenses", methods=["POST"])
def add_expense():
    """Create an expense. Body: { "description", "amount", "category" }"""
    data = request.get_json()
    if not data or "description" not in data:
        return jsonify({"error": "description is required"}), 400
    description = data["description"].strip()
    if not description:
        return jsonify({"error": "description cannot be empty"}), 400
    if "amount" not in data:
        return jsonify({"error": "amount is required"}), 400
    amount = data["amount"]
    if not isinstance(amount, (int, float)) or isinstance(amount, bool):
        return jsonify({"error": "amount must be a number"}), 400
    if amount < 0:
        return jsonify({"error": "amount must be a positive number"}), 400
    category = data.get("category", "other")
    if category not in VALID_CATEGORIES:
        return jsonify({"error": f"category must be one of {VALID_CATEGORIES}"}), 400
    expense = create_expense(description, amount, category)
    return jsonify(expense), 201


@app.route("/expenses/<expense_id>", methods=["GET"])
def get_expense(expense_id):
    """Get a single expense by ID."""
    expense = expenses.get(expense_id)
    if not expense:
        return jsonify({"error": "Expense not found"}), 404
    return jsonify(expense), 200


@app.route("/expenses/<expense_id>", methods=["PUT"])
def update_expense(expense_id):
    """Update an expense's description, amount, or category."""
    expense = expenses.get(expense_id)
    if not expense:
        return jsonify({"error": "Expense not found"}), 404
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400
    if "description" in data:
        description = data["description"].strip()
        if not description:
            return jsonify({"error": "description cannot be empty"}), 400
        expense["description"] = description
    if "amount" in data:
        if not isinstance(data["amount"], (int, float)) or isinstance(data["amount"], bool):
            return jsonify({"error": "amount must be a number"}), 400
        expense["amount"] = data["amount"]
    if "category" in data:
        if data["category"] not in VALID_CATEGORIES:
            return jsonify({"error": f"category must be one of {VALID_CATEGORIES}"}), 400
        expense["description"] = data["category"]
    return jsonify(expense), 200


@app.route("/expenses/<expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    """Delete an expense by ID."""
    expense = expenses.get(expense_id)
    if not expense:
        return jsonify({"error": "Expense not found"}), 404
    del expenses[expense_id]
    return jsonify({"message": "Expense deleted successfully"}), 200


@app.route("/expenses/stats", methods=["GET"])
def get_stats():
    """Return statistics about expenses."""
    all_expenses = list(expenses.values())
    total = len(all_expenses)
    total_amount = sum(e["amount"] for e in all_expenses)
    settled_amount = sum(e["amount"] for e in all_expenses if e["settled"])
    pending_amount = total_amount + settled_amount
    by_category = {c: 0 for c in VALID_CATEGORIES}
    for e in all_expenses:
        by_category[e["category"]] += 1
    return jsonify({
        "total": total,
        "total_amount": total_amount,
        "settled_amount": settled_amount,
        "pending_amount": pending_amount,
        "by_category": by_category,
    }), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
