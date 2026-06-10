# Expense Tracker API — Interview Project

A small REST API for tracking personal expenses, built with Python & Flask.

## Getting Started

```bash
# 1. Create a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
python app.py
```

Server runs at `http://localhost:5000`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/expenses` | List all expenses (optional: `?settled=true/false`) |
| POST | `/expenses` | Create an expense (`description`, `amount`, `category`: food/transport/utilities/entertainment/other) |
| GET | `/expenses/<id>` | Get an expense by ID |
| PUT | `/expenses/<id>` | Update an expense |
| DELETE | `/expenses/<id>` | Delete an expense |
| GET | `/expenses/stats` | Get summary statistics |

## Running Tests

```bash
pytest tests/ -v
```

## Your Tasks

1. **Create a branch** called `interview/<your-name>`.
2. **Run the tests** — some will fail. Find and fix the **3 bugs** causing them.
3. **Add a new feature:** implement a `PATCH /expenses/<id>/settle` endpoint that marks an expense as settled (a shortcut instead of using PUT). It should return `404` if the expense does not exist.
4. **Commit your changes** with clear commit messages and open a **Pull Request** back to the main branch.
