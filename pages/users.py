from pydantic import ValidationError
import streamlit as st

import db
from models import UserCreate
from ui import apply_theme, page_header


st.set_page_config(page_title="Users", layout="wide")
apply_theme()
page_header("People", "Users", "Manage the people who can be selected when recording a transaction.")


def refresh() -> None:
    st.cache_data.clear()
    st.rerun()


with st.form("add_user", clear_on_submit=True):
    name = st.text_input("User name")
    submitted = st.form_submit_button("Add user", type="primary")

if submitted:
    try:
        user = UserCreate(name=name)
        db.create_user(user.name)
        st.success("User added.")
        refresh()
    except ValidationError as exc:
        for error in exc.errors():
            st.error(error["msg"])
    except Exception as exc:
        st.error(f"Could not add user: {exc}")

st.subheader("Manage users")
rows = db.get_users()
if not rows:
    st.info("No users yet.")
else:
    names = " · ".join(row["name"] for row in rows)
    st.caption(f"{len(rows)} user{'s' if len(rows) != 1 else ''} available for transactions: {names}")

    with st.expander("Edit or delete a user"):
        selected = st.selectbox("User", rows, format_func=lambda row: row["name"])
        new_name = st.text_input("Name", selected["name"])
        left, right = st.columns(2)
        if left.button("Update user", type="primary"):
            try:
                user = UserCreate(name=new_name)
                db.update_user(selected["id"], user.name)
                refresh()
            except ValidationError as exc:
                for error in exc.errors():
                    st.error(error["msg"])
        if right.button("Delete user"):
            try:
                db.delete_user(selected["id"])
                refresh()
            except Exception as exc:
                st.error(f"Could not delete user. They may be used by expenses. {exc}")
