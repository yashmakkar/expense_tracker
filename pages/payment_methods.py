from pydantic import ValidationError
import streamlit as st

import db
from models import PaymentMethodCreate


st.set_page_config(page_title="Payment Methods", layout="wide")
st.title("Payment Method Management")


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

st.subheader("Payment Methods")
rows = db.get_payment_methods()
if not rows:
    st.info("No payment methods yet.")
else:
    for row in rows:
        cols = st.columns([3, 1, 1])
        cols[0].write(row["name"])
        cols[1].write("Active" if row["is_active"] else "Inactive")
        action = "Disable" if row["is_active"] else "Enable"
        if cols[2].button(action, key=f"payment-method-{row['id']}"):
            db.set_payment_method_active(row["id"], not row["is_active"])
            refresh()
