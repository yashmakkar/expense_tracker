from datetime import date
from decimal import Decimal

import streamlit as st

import db
from dashboard_view import render_dashboard
from models import ExpenseCreate
from ui import apply_theme, page_header


st.set_page_config(page_title="Expense Tracker", layout="wide", page_icon="💸")


def options(rows):
    return {row["name"]: row["id"] for row in rows}


def home() -> None:
    apply_theme()
    left, right = st.columns([1.55, 1])
    with left:
        page_header("Personal finance, made calm", "Expense Tracker", "Your spending and cash flow, all in one place.")
    with right.container(border=True):
        st.subheader("Quick entry")
        users = options(db.get_users())
        categories = options(db.get_categories(active_only=True))
        methods = options(db.get_payment_methods(active_only=True))
        groups = {"No group": None} | options(db.get_groups())
        if not users or not categories or not methods:
            st.warning("Add users, categories, and payment methods in Settings first.")
        else:
            category_name = st.selectbox("Category", list(categories), key="home_category")
            subcategories = {"No subcategory": None} | options(db.get_subcategories(categories[category_name], active_only=True))
            with st.form("quick_expense", clear_on_submit=True):
                amount = st.number_input("Amount", min_value=0.0, step=100.0, format="%.2f")
                entry_date = st.date_input("Date", value=date.today())
                paid_by = st.selectbox("Paid by", list(users))
                subcategory = st.selectbox("Subcategory", list(subcategories))
                payment_method = st.selectbox("Payment method", list(methods))
                group = st.selectbox("Group", list(groups))
                expense_type = st.radio("Type", ["expense", "income"], horizontal=True)
                description = st.text_input("Note (optional)")
                saved = st.form_submit_button("Save transaction", type="primary", use_container_width=True)
            if saved:
                try:
                    db.create_expense(ExpenseCreate(date=entry_date, amount=Decimal(str(amount)), paid_by=users[paid_by], category_id=categories[category_name], subcategory_id=subcategories[subcategory], group_id=groups[group], payment_method_id=methods[payment_method], description=description, expense_type=expense_type))
                    st.cache_data.clear()
                    st.success("Transaction saved.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not save transaction: {exc}")

    st.subheader("Dashboard")
    render_dashboard(show_transactions=True)


navigation = st.navigation(
    {
        "Workspace": [
            st.Page(home, title="Home", icon="🏠", default=True),
            st.Page("pages/dashboard.py", title="Dashboard", icon="📊"),
        ],
        "Manage": [st.Page("pages/settings.py", title="Settings", icon="⚙️")],
    }
)
navigation.run()
