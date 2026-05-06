from datetime import date

import plotly.express as px
import streamlit as st

import db
from utils import format_currency, with_currency_column


st.set_page_config(page_title="Dashboard", layout="wide")
st.title("Dashboard")

with st.sidebar:
    st.header("Filters")
    start_date = st.date_input("Start date", value=None)
    end_date = st.date_input("End date", value=date.today())

if start_date and end_date and start_date > end_date:
    st.error("Start date must be before end date.")
    st.stop()

category_summary = db.get_category_summary(start_date, end_date)
monthly_summary = db.get_monthly_summary(start_date, end_date)
payment_summary = db.get_payment_method_summary(start_date, end_date)
paid_by_summary = db.get_paid_by_summary(start_date, end_date)
expenses = db.get_expenses(start_date=start_date, end_date=end_date)

total_expense = expenses.loc[expenses["expense_type"] == "expense", "amount"].sum() if not expenses.empty else 0
total_income = expenses.loc[expenses["expense_type"] == "income", "amount"].sum() if not expenses.empty else 0
balance = total_income - total_expense

metric_cols = st.columns(3)
metric_cols[0].metric("Expense", format_currency(total_expense))
metric_cols[1].metric("Income", format_currency(total_income))
metric_cols[2].metric("Net", format_currency(balance))

st.subheader("Category-wise Summary")
cat_cols = st.columns([1, 1])
if category_summary.empty:
    st.info("No category data for the selected period.")
else:
    category_chart = category_summary.assign(
        total_display=category_summary["total"].apply(format_currency)
    )
    cat_cols[0].dataframe(
        with_currency_column(category_summary, "total"), use_container_width=True, hide_index=True
    )
    fig = px.pie(category_summary, names="category", values="total", hole=0.35)
    fig.update_traces(
        customdata=category_chart[["total_display"]],
        hovertemplate="%{label}<br>%{customdata[0]}<extra></extra>",
    )
    cat_cols[1].plotly_chart(fig, use_container_width=True)

st.subheader("Monthly Summary")
if monthly_summary.empty:
    st.info("No monthly data for the selected period.")
else:
    monthly_chart = monthly_summary.assign(
        total_display=monthly_summary["total"].apply(format_currency)
    )
    fig = px.bar(
        monthly_chart,
        x="month",
        y="total",
        color="expense_type",
        barmode="group",
        text="total_display",
        custom_data=["total_display"],
    )
    fig.update_yaxes(tickprefix="₹ ")
    fig.update_traces(hovertemplate="%{x}<br>%{customdata[0]}<extra></extra>")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(with_currency_column(monthly_summary, "total"), use_container_width=True, hide_index=True)

st.subheader("Payment Method Summary")
if payment_summary.empty:
    st.info("No payment method data for the selected period.")
else:
    left, right = st.columns([1, 1])
    payment_chart = payment_summary.assign(
        total_display=payment_summary["total"].apply(format_currency)
    )
    fig = px.pie(payment_summary, names="payment_method", values="total", hole=0.35)
    fig.update_traces(
        customdata=payment_chart[["total_display"]],
        hovertemplate="%{label}<br>%{customdata[0]}<extra></extra>",
    )
    left.plotly_chart(fig, use_container_width=True)
    right.dataframe(with_currency_column(payment_summary, "total"), use_container_width=True, hide_index=True)

st.subheader("Paid By Summary")
if paid_by_summary.empty:
    st.info("No paid-by data for the selected period.")
else:
    left, right = st.columns([1, 1])
    paid_by_chart = paid_by_summary.assign(
        total_display=paid_by_summary["total"].apply(format_currency)
    )
    fig = px.bar(
        paid_by_chart,
        x="paid_by",
        y="total",
        text="total_display",
        custom_data=["total_display"],
    )
    fig.update_yaxes(tickprefix="₹ ")
    fig.update_traces(hovertemplate="%{x}<br>%{customdata[0]}<extra></extra>")
    left.plotly_chart(fig, use_container_width=True)
    right.dataframe(with_currency_column(paid_by_summary, "total"), use_container_width=True, hide_index=True)

st.subheader("Transactions")
if expenses.empty:
    st.info("No transactions found.")
else:
    st.dataframe(with_currency_column(expenses, "amount"), use_container_width=True, hide_index=True)
    st.download_button(
        "Export CSV",
        expenses.to_csv(index=False),
        file_name="expenses.csv",
        mime="text/csv",
    )
