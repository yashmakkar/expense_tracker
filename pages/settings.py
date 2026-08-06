import streamlit as st

import db
from models import CategoryCreate, GroupCreate, PaymentMethodCreate, UserCreate
from ui import apply_theme, page_header


apply_theme()
page_header("Configuration", "Settings", "Manage the people, categories, payment methods, and groups used throughout the app.")


def refresh() -> None:
    st.cache_data.clear()
    st.rerun()


users_tab, categories_tab, payments_tab, groups_tab = st.tabs(["Users", "Categories", "Payment methods", "Groups"])

with users_tab:
    with st.form("settings_add_user", clear_on_submit=True):
        user_name = st.text_input("User name")
        add_user = st.form_submit_button("Add user", type="primary")
    if add_user:
        try:
            db.create_user(UserCreate(name=user_name).name)
            refresh()
        except Exception as exc:
            st.error(f"Could not add user: {exc}")
    users = db.get_users()
    if users:
        st.caption("Current users: " + " · ".join(user["name"] for user in users))

with categories_tab:
    first, second = st.tabs(["Add category", "Add subcategory"])
    with first:
        with st.form("settings_add_category", clear_on_submit=True):
            category_name = st.text_input("Category name")
            add_category = st.form_submit_button("Add category", type="primary")
        if add_category:
            try:
                db.create_category(CategoryCreate(name=category_name).name)
                refresh()
            except Exception as exc:
                st.error(f"Could not add category: {exc}")
    with second:
        category_rows = db.get_categories()
        category_options = {row["name"]: row["id"] for row in category_rows}
        with st.form("settings_add_subcategory", clear_on_submit=True):
            subcategory_name = st.text_input("Subcategory name")
            parent = st.selectbox("Category", list(category_options))
            add_subcategory = st.form_submit_button("Add subcategory", type="primary")
        if add_subcategory:
            try:
                db.create_subcategory(CategoryCreate(name=subcategory_name).name, category_options[parent])
                refresh()
            except Exception as exc:
                st.error(f"Could not add subcategory: {exc}")
    rows = db.get_categories()
    category_options = {row["name"]: row["id"] for row in rows}
    with st.form("settings_category_availability"):
        enabled = st.multiselect("Available categories", list(category_options), default=[row["name"] for row in rows if row["is_active"]])
        save_categories = st.form_submit_button("Save availability", type="primary")
    if save_categories:
        enabled_ids = {category_options[name] for name in enabled}
        for category_id in category_options.values():
            db.set_category_active(category_id, category_id in enabled_ids)
        refresh()

with payments_tab:
    with st.form("settings_add_payment", clear_on_submit=True):
        payment_name = st.text_input("Payment method name")
        add_payment = st.form_submit_button("Add payment method", type="primary")
    if add_payment:
        try:
            db.create_payment_method(PaymentMethodCreate(name=payment_name).name)
            refresh()
        except Exception as exc:
            st.error(f"Could not add payment method: {exc}")
    rows = db.get_payment_methods()
    method_options = {row["name"]: row["id"] for row in rows}
    with st.form("settings_payment_availability"):
        enabled = st.multiselect("Available payment methods", list(method_options), default=[row["name"] for row in rows if row["is_active"]])
        save_methods = st.form_submit_button("Save availability", type="primary")
    if save_methods:
        enabled_ids = {method_options[name] for name in enabled}
        for method_id in method_options.values():
            db.set_payment_method_active(method_id, method_id in enabled_ids)
        refresh()

with groups_tab:
    with st.form("settings_add_group", clear_on_submit=True):
        group_name = st.text_input("Group name")
        group_type = st.text_input("Type", placeholder="Trip, event, household")
        add_group = st.form_submit_button("Add group", type="primary")
    if add_group:
        try:
            group = GroupCreate(name=group_name, type=group_type)
            db.create_group(group.name, group.type)
            refresh()
        except Exception as exc:
            st.error(f"Could not add group: {exc}")
    groups = db.get_groups()
    if groups:
        st.caption("Current groups: " + " · ".join(group["name"] for group in groups))
