from __future__ import annotations

from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from pathlib import Path
import sqlite3
from typing import Any, Iterator

import pandas as pd

from models import ExpenseCreate
from settings import get_settings


SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def get_database_path() -> Path:
    return get_settings().database_path


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(get_database_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text())


def normalize_param(value: Any) -> Any:
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    return value


def normalize_params(params: tuple[Any, ...]) -> tuple[Any, ...]:
    return tuple(normalize_param(param) for param in params)


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with get_connection() as conn:
        cur = conn.execute(query, normalize_params(params))
        return [dict(row) for row in cur.fetchall()]


def fetch_dataframe(query: str, params: tuple[Any, ...] = ()) -> pd.DataFrame:
    rows = fetch_all(query, params)
    return pd.DataFrame(rows)


def execute(query: str, params: tuple[Any, ...] = ()) -> None:
    with get_connection() as conn:
        conn.execute(query, normalize_params(params))


def create_user(name: str) -> None:
    execute("INSERT INTO users (name) VALUES (?)", (name.strip(),))


def update_user(user_id: int, name: str) -> None:
    execute("UPDATE users SET name = ? WHERE id = ?", (name.strip(), user_id))


def delete_user(user_id: int) -> None:
    execute("DELETE FROM users WHERE id = ?", (user_id,))


def get_users() -> list[dict[str, Any]]:
    return fetch_all("SELECT id, name FROM users ORDER BY name")


def create_category(name: str) -> None:
    execute("INSERT INTO categories (name) VALUES (?)", (name.strip(),))


def create_subcategory(name: str, category_id: int) -> None:
    execute(
        "INSERT INTO subcategories (name, category_id) VALUES (?, ?)",
        (name.strip(), category_id),
    )


def update_category(category_id: int, name: str, is_active: bool) -> None:
    execute(
        "UPDATE categories SET name = ?, is_active = ? WHERE id = ?",
        (name.strip(), int(is_active), category_id),
    )


def set_category_active(category_id: int, is_active: bool) -> None:
    execute("UPDATE categories SET is_active = ? WHERE id = ?", (int(is_active), category_id))


def get_categories(active_only: bool = False) -> list[dict[str, Any]]:
    active_filter = "WHERE is_active = 1" if active_only else ""
    return fetch_all(f"SELECT id, name, is_active FROM categories {active_filter} ORDER BY name")


def get_root_categories(active_only: bool = False) -> list[dict[str, Any]]:
    return get_categories(active_only=active_only)


def get_subcategories(category_id: int, active_only: bool = False) -> list[dict[str, Any]]:
    active_filter = "AND is_active = 1" if active_only else ""
    return fetch_all(
        f"SELECT id, name, is_active, category_id FROM subcategories WHERE category_id = ? {active_filter} ORDER BY name",
        (category_id,),
    )


def create_group(name: str, group_type: str | None) -> None:
    execute("INSERT INTO groups (name, type) VALUES (?, ?)", (name.strip(), group_type))


def update_group(group_id: int, name: str, group_type: str | None) -> None:
    execute(
        "UPDATE groups SET name = ?, type = ? WHERE id = ?",
        (name.strip(), group_type, group_id),
    )


def delete_group(group_id: int) -> None:
    execute("DELETE FROM groups WHERE id = ?", (group_id,))


def get_groups() -> list[dict[str, Any]]:
    return fetch_all("SELECT id, name, type FROM groups ORDER BY name")


def create_payment_method(name: str) -> None:
    execute("INSERT INTO payment_methods (name) VALUES (?)", (name.strip(),))


def update_payment_method(method_id: int, name: str, is_active: bool) -> None:
    execute(
        "UPDATE payment_methods SET name = ?, is_active = ? WHERE id = ?",
        (name.strip(), int(is_active), method_id),
    )


def set_payment_method_active(method_id: int, is_active: bool) -> None:
    execute("UPDATE payment_methods SET is_active = ? WHERE id = ?", (int(is_active), method_id))


def get_payment_methods(active_only: bool = False) -> list[dict[str, Any]]:
    if active_only:
        return fetch_all(
            "SELECT id, name, is_active FROM payment_methods WHERE is_active = 1 ORDER BY name"
        )
    return fetch_all("SELECT id, name, is_active FROM payment_methods ORDER BY name")


def create_expense(expense: ExpenseCreate) -> None:
    execute(
        """
        INSERT INTO expenses (
            date, amount, paid_by, category_id, subcategory_id, group_id, payment_method_id,
            description, expense_type
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            expense.date,
            expense.amount,
            expense.paid_by,
            expense.category_id,
            expense.subcategory_id,
            expense.group_id,
            expense.payment_method_id,
            expense.description,
            expense.expense_type,
        ),
    )


def update_expense(expense_id: int, expense: ExpenseCreate) -> None:
    execute(
        """
        UPDATE expenses
        SET date = ?,
            amount = ?,
            paid_by = ?,
            category_id = ?,
            subcategory_id = ?,
            group_id = ?,
            payment_method_id = ?,
            description = ?,
            expense_type = ?
        WHERE id = ?
        """,
        (
            expense.date,
            expense.amount,
            expense.paid_by,
            expense.category_id,
            expense.subcategory_id,
            expense.group_id,
            expense.payment_method_id,
            expense.description,
            expense.expense_type,
            expense_id,
        ),
    )


def delete_expense(expense_id: int) -> None:
    execute("DELETE FROM expenses WHERE id = ?", (expense_id,))


def get_expense_records() -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT
            e.id,
            e.date,
            e.amount,
            e.paid_by,
            e.category_id,
            e.subcategory_id,
            e.group_id,
            e.payment_method_id,
            e.description,
            e.expense_type,
            u.name AS paid_by_name,
            c.name AS category_name,
            sc.name AS subcategory_name,
            g.name AS group_name,
            pm.name AS payment_method_name
        FROM expenses e
        JOIN users u ON u.id = e.paid_by
        JOIN categories c ON c.id = e.category_id
        LEFT JOIN subcategories sc ON sc.id = e.subcategory_id
        JOIN payment_methods pm ON pm.id = e.payment_method_id
        LEFT JOIN groups g ON g.id = e.group_id
        ORDER BY e.date DESC, e.created_at DESC, e.id DESC
        """
    )


def get_expenses(
    *,
    start_date: Any | None = None,
    end_date: Any | None = None,
    user_id: int | None = None,
    group_id: int | None = None,
    payment_method_id: int | None = None,
) -> pd.DataFrame:
    query = """
        SELECT
            e.id,
            e.date,
            e.amount,
            e.expense_type,
            u.name AS paid_by,
            c.name AS category,
            sc.name AS subcategory,
            g.name AS group_name,
            pm.name AS payment_method,
            e.description,
            e.created_at
        FROM expenses e
        JOIN users u ON u.id = e.paid_by
        JOIN categories c ON c.id = e.category_id
        LEFT JOIN subcategories sc ON sc.id = e.subcategory_id
        JOIN payment_methods pm ON pm.id = e.payment_method_id
        LEFT JOIN groups g ON g.id = e.group_id
        WHERE (? IS NULL OR e.date >= ?)
          AND (? IS NULL OR e.date <= ?)
          AND (? IS NULL OR e.paid_by = ?)
          AND (? IS NULL OR e.group_id = ?)
          AND (? IS NULL OR e.payment_method_id = ?)
        ORDER BY e.date DESC, e.created_at DESC
    """
    return fetch_dataframe(
        query,
        (
            start_date,
            start_date,
            end_date,
            end_date,
            user_id,
            user_id,
            group_id,
            group_id,
            payment_method_id,
            payment_method_id,
        ),
    )


def get_category_summary(start_date: Any | None = None, end_date: Any | None = None) -> pd.DataFrame:
    return fetch_dataframe(
        """
        SELECT c.name AS category, SUM(e.amount) AS total
        FROM expenses e
        JOIN categories c ON c.id = e.category_id
        WHERE e.expense_type = 'expense'
          AND (? IS NULL OR e.date >= ?)
          AND (? IS NULL OR e.date <= ?)
        GROUP BY c.name
        ORDER BY total DESC
        """,
        (start_date, start_date, end_date, end_date),
    )


def get_monthly_summary(start_date: Any | None = None, end_date: Any | None = None) -> pd.DataFrame:
    return fetch_dataframe(
        """
        SELECT strftime('%Y-%m', e.date) AS month,
               e.expense_type,
               SUM(e.amount) AS total
        FROM expenses e
        WHERE (? IS NULL OR e.date >= ?)
          AND (? IS NULL OR e.date <= ?)
        GROUP BY strftime('%Y-%m', e.date), e.expense_type
        ORDER BY month
        """,
        (start_date, start_date, end_date, end_date),
    )


def get_payment_method_summary(
    start_date: Any | None = None, end_date: Any | None = None
) -> pd.DataFrame:
    return fetch_dataframe(
        """
        SELECT pm.name AS payment_method, SUM(e.amount) AS total
        FROM expenses e
        JOIN payment_methods pm ON pm.id = e.payment_method_id
        WHERE e.expense_type = 'expense'
          AND (? IS NULL OR e.date >= ?)
          AND (? IS NULL OR e.date <= ?)
        GROUP BY pm.name
        ORDER BY total DESC
        """,
        (start_date, start_date, end_date, end_date),
    )


def get_paid_by_summary(start_date: Any | None = None, end_date: Any | None = None) -> pd.DataFrame:
    return fetch_dataframe(
        """
        SELECT u.name AS paid_by, SUM(e.amount) AS total
        FROM expenses e
        JOIN users u ON u.id = e.paid_by
        WHERE e.expense_type = 'expense'
          AND (? IS NULL OR e.date >= ?)
          AND (? IS NULL OR e.date <= ?)
        GROUP BY u.name
        ORDER BY total DESC
        """,
        (start_date, start_date, end_date, end_date),
    )
