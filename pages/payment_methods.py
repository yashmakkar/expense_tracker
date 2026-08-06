from pydantic import ValidationError
import streamlit as st

import db
from models import PaymentMethodCreate
from ui import apply_theme, page_header


st.set_page_config(page_title="Payment Methods", layout="wide")
apply_theme()
page_header("How you pay", "Payment methods", "Control which payment methods are available for new transactions.")


def refresh() -> None:
    st.cache_data.clear()
    st.rerun()


with st.form("add_payment_method", clear_on_submit=True):
    name = st.text_input("Payment method name")
    submitted = st.form_submit_button("Add payment method", type="primary")

if submitted:
    try:
        payment_method = PaymentMethodCreate(name=name)
        db.create_payment_method(payment_method.name)
        st.success("Payment method added.")
        refresh()
    except ValidationError as exc:
        for error in exc.errors():
            st.error(error["msg"])
    except Exception as exc:
        st.error(f"Could not add payment method: {exc}")

st.subheader("Available payment methods")
rows = db.get_payment_methods()
if not rows:
    st.info("No payment methods yet.")
else:
    method_options = {row["name"]: row["id"] for row in rows}
    active_methods = [row["name"] for row in rows if row["is_active"]]
    with st.form("active_payment_methods"):
        selected_methods = st.multiselect(
            "Choose the payment methods available in new transactions",
            list(method_options),
            default=active_methods,
        )
        active_submitted = st.form_submit_button("Save availability", type="primary")

    if active_submitted:
        selected_ids = {method_options[name] for name in selected_methods}
        for method_id in method_options.values():
            db.set_payment_method_active(method_id, method_id in selected_ids)
        st.success("Payment method availability updated.")
        refresh()
