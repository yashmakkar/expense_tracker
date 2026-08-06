from datetime import date
from decimal import Decimal

from pydantic import ValidationError
import streamlit as st

import db
from models import ExpenseCreate
from ui import apply_theme, page_header
from utils import format_currency


st.set_page_config(page_title="Add Expense", layout="wide")
apply_theme()


@st.cache_data(ttl=300)
def cached_users():
    return db.get_users()


@st.cache_data(ttl=300)
def cached_root_categories():
    return db.get_root_categories(active_only=True)


@st.cache_data(ttl=300)
def cached_subcategories(category_id: int, active_only: bool = True):
    return db.get_subcategories(category_id, active_only=active_only)


@st.cache_data(ttl=300)
def cached_groups():
    return db.get_groups()


@st.cache_data(ttl=300)
def cached_payment_methods():
    return db.get_payment_methods(active_only=True)


@st.cache_data(ttl=300)
def cached_all_payment_methods():
    return db.get_payment_methods()


def option_map(rows):
    return {row["name"]: row["id"] for row in rows}


def id_index(options: dict[str, int | None], selected_id: int | None) -> int:
    values = list(options.values())
    return values.index(selected_id) if selected_id in values else 0


def expense_label(expense: dict) -> str:
    group = f" | {expense['group_name']}" if expense["group_name"] else ""
    subcategory = f" / {expense['subcategory_name']}" if expense["subcategory_name"] else ""
    return (
        f"#{expense['id']} | {expense['date']} | {expense['expense_type']} | "
        f"{expense['category_name']}{subcategory} | {format_currency(expense['amount'])}{group}"
    )


page_header("Quick capture", "Add a transaction", "Record an expense or income in a few seconds. You can edit it later if needed.")

users = cached_users()
categories = cached_root_categories()
groups = cached_groups()
payment_methods = cached_payment_methods()
all_payment_methods = cached_all_payment_methods()

missing = []
if not users:
    missing.append("users")
if not categories:
    missing.append("active categories")
if not payment_methods:
    missing.append("active payment methods")

if missing:
    st.warning(f"Add {', '.join(missing)} before recording expenses.")
    st.stop()

user_options = option_map(users)
category_options = option_map(categories)
group_options = {"No group": None} | option_map(groups)
method_options = option_map(payment_methods)
all_method_options = option_map(all_payment_methods)

category_label = st.selectbox("Category", list(category_options), key="new_category")
selected_subcategories = cached_subcategories(category_options[category_label])
subcategory_options = {"No subcategory": None} | option_map(selected_subcategories)

with st.form("expense_form", clear_on_submit=True):
    left, right = st.columns(2)
    with left:
        expense_date = st.date_input("Date", value=date.today())
        amount = st.number_input("Amount", min_value=0.0, step=100.0, format="%.2f")
        paid_by_label = st.selectbox("Paid By", list(user_options))
        subcategory_label = st.selectbox("Subcategory", list(subcategory_options))
    with right:
        group_label = st.selectbox("Group", list(group_options))
        method_label = st.selectbox("Payment Method", list(method_options))
        expense_type = st.radio("Expense Type", ["expense", "income"], horizontal=True)
        description = st.text_area("Description", max_chars=500)

    submitted = st.form_submit_button("Save transaction", type="primary")

if submitted:
    try:
        expense = ExpenseCreate(
            date=expense_date,
            amount=Decimal(str(amount)),
            paid_by=user_options[paid_by_label],
            category_id=category_options[category_label],
            subcategory_id=subcategory_options[subcategory_label],
            group_id=group_options[group_label],
            payment_method_id=method_options[method_label],
            description=description,
            expense_type=expense_type,
        )
        db.create_expense(expense)
        st.cache_data.clear()
        st.success("Transaction saved.")
    except ValidationError as exc:
        for error in exc.errors():
            st.error(error["msg"])
    except Exception as exc:
        st.error(f"Could not save transaction: {exc}")

st.divider()
st.subheader("Edit a transaction")

expense_records = db.get_expense_records()
if not expense_records:
    st.info("No transactions available to update.")
else:
    selected_expense = st.selectbox(
        "Select transaction",
        expense_records,
        format_func=expense_label,
    )

    selected_date = date.fromisoformat(selected_expense["date"])
    selected_group_id = selected_expense["group_id"]
    selected_expense_type_index = ["expense", "income"].index(selected_expense["expense_type"])
    widget_suffix = selected_expense["id"]
    updated_category_label = st.selectbox(
        "Category",
        list(category_options),
        index=id_index(category_options, selected_expense["category_id"]),
        key=f"update_category_choice_{widget_suffix}",
    )
    update_subcategory_options = {"No subcategory": None} | option_map(
        cached_subcategories(category_options[updated_category_label], active_only=False)
    )

    with st.form("update_expense_form"):
        left, right = st.columns(2)
        with left:
            updated_date = st.date_input("Date", value=selected_date, key=f"update_date_{widget_suffix}")
            updated_amount = st.number_input(
                "Amount",
                min_value=0.0,
                step=100.0,
                format="%.2f",
                value=float(selected_expense["amount"]),
                key=f"update_amount_{widget_suffix}",
            )
            updated_paid_by_label = st.selectbox(
                "Paid By",
                list(user_options),
                index=id_index(user_options, selected_expense["paid_by"]),
                key=f"update_paid_by_{widget_suffix}",
            )
            updated_subcategory_label = st.selectbox(
                "Subcategory",
                list(update_subcategory_options),
                index=id_index(update_subcategory_options, selected_expense["subcategory_id"]),
                key=f"update_subcategory_{widget_suffix}",
            )
        with right:
            updated_group_label = st.selectbox(
                "Group",
                list(group_options),
                index=id_index(group_options, selected_group_id),
                key=f"update_group_{widget_suffix}",
            )
            updated_method_label = st.selectbox(
                "Payment Method",
                list(all_method_options),
                index=id_index(all_method_options, selected_expense["payment_method_id"]),
                key=f"update_method_{widget_suffix}",
            )
            updated_expense_type = st.radio(
                "Expense Type",
                ["expense", "income"],
                index=selected_expense_type_index,
                horizontal=True,
                key=f"update_expense_type_{widget_suffix}",
            )
            updated_description = st.text_area(
                "Description",
                value=selected_expense["description"] or "",
                max_chars=500,
                key=f"update_description_{widget_suffix}",
            )

        update_submitted = st.form_submit_button("Update transaction", type="primary")

    if update_submitted:
        try:
            expense = ExpenseCreate(
                date=updated_date,
                amount=Decimal(str(updated_amount)),
                paid_by=user_options[updated_paid_by_label],
                category_id=category_options[updated_category_label],
                subcategory_id=update_subcategory_options[updated_subcategory_label],
                group_id=group_options[updated_group_label],
                payment_method_id=all_method_options[updated_method_label],
                description=updated_description,
                expense_type=updated_expense_type,
            )
            db.update_expense(selected_expense["id"], expense)
            st.cache_data.clear()
            st.success("Transaction updated.")
            st.rerun()
        except ValidationError as exc:
            for error in exc.errors():
                st.error(error["msg"])
        except Exception as exc:
            st.error(f"Could not update transaction: {exc}")
