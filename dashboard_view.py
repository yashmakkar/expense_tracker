from datetime import date

import plotly.express as px
import streamlit as st

import db
from utils import format_currency, with_currency_column


def render_dashboard(start_date=None, end_date=None, show_transactions: bool = True) -> None:
    end_date = end_date or date.today()
    category_summary = db.get_category_summary(start_date, end_date)
    monthly_summary = db.get_monthly_summary(start_date, end_date)
    payment_summary = db.get_payment_method_summary(start_date, end_date)
    paid_by_summary = db.get_paid_by_summary(start_date, end_date)
    expenses = db.get_expenses(start_date=start_date, end_date=end_date)

    total_expense = expenses.loc[expenses["expense_type"] == "expense", "amount"].sum() if not expenses.empty else 0
    total_income = expenses.loc[expenses["expense_type"] == "income", "amount"].sum() if not expenses.empty else 0
    metrics = st.columns(3)
    metrics[0].metric("Spent", format_currency(total_expense))
    metrics[1].metric("Received", format_currency(total_income))
    metrics[2].metric("Net flow", format_currency(total_income - total_expense))

    cards = st.columns(2)
    with cards[0].container(border=True):
        st.subheader("Spending by category")
        if category_summary.empty:
            st.caption("No expense data yet.")
        else:
            st.plotly_chart(px.pie(category_summary, names="category", values="total", hole=.55), use_container_width=True)
    with cards[1].container(border=True):
        st.subheader("Monthly cash flow")
        if monthly_summary.empty:
            st.caption("No transaction data yet.")
        else:
            st.plotly_chart(px.bar(monthly_summary, x="month", y="total", color="expense_type", barmode="group"), use_container_width=True)

    cards = st.columns(2)
    with cards[0].container(border=True):
        st.subheader("Payment methods")
        if payment_summary.empty:
            st.caption("No expense data yet.")
        else:
            st.plotly_chart(px.pie(payment_summary, names="payment_method", values="total", hole=.55), use_container_width=True)
    with cards[1].container(border=True):
        st.subheader("Who paid")
        if paid_by_summary.empty:
            st.caption("No expense data yet.")
        else:
            st.plotly_chart(px.bar(paid_by_summary, x="paid_by", y="total"), use_container_width=True)

    if show_transactions:
        st.subheader("All transactions")
        if expenses.empty:
            st.info("No transactions recorded yet.")
        else:
            st.dataframe(with_currency_column(expenses, "amount"), use_container_width=True, hide_index=True)
            st.download_button("Export CSV", expenses.to_csv(index=False), "expenses.csv", "text/csv")
