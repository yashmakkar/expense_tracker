from datetime import date

import streamlit as st

from dashboard_view import render_dashboard
from ui import apply_theme, page_header


apply_theme()
page_header("Your money at a glance", "Dashboard", "Review your cash flow and spending patterns.")

with st.sidebar:
    st.header("Date range")
    start_date = st.date_input("Start date", value=None)
    end_date = st.date_input("End date", value=date.today())

if start_date and start_date > end_date:
    st.error("Start date must be before end date.")
else:
    render_dashboard(start_date, end_date)
