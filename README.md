# Personal Expense Tracker

A Streamlit and SQLite expense tracker with master-data management,
transaction entry, Plotly dashboards, filtering, and CSV export.

## Features

- Add expenses and income with user, category, group, and payment method.
- Update existing expense and income transactions.
- Manage users, categories, groups, and payment methods.
- Soft-disable categories and payment methods.
- Dashboard summaries by category, month, payment method, and paid-by user.
- Date filters and transaction export.
- Parameterized SQL through a centralized `db.py` data layer.
- Pydantic models for form validation and Pydantic Settings for `.env` config.

## Setup

1. Create a local `.env` file. This file is ignored by git, so each machine can
keep its own database location:

```env
SQLITE_DATABASE_PATH=expense_tracker.db
```

Update the path if you want to store the SQLite database somewhere other than
the project root. The app loads this file automatically.

2. Install dependencies:

```bash
uv sync
```

3. Initialize tables and seed default categories/payment methods:

```bash
uv run python init_db.py
```

4. Run the app:

```bash
uv run streamlit run app.py
```

5. Open the app in your browser.

## Project Structure

- `settings.py`: cached Pydantic Settings loaded from `.env`.
- `models.py`: Pydantic validation models for user input.
- `db.py`: SQLite connection and parameterized SQL queries.
- `app.py`: Streamlit entry point.
- `pages/`: Streamlit pages for transactions, dashboards, and management.
