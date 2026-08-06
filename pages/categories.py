from pydantic import ValidationError
import streamlit as st

import db
from models import CategoryCreate
from ui import apply_theme, page_header


st.set_page_config(page_title="Categories", layout="wide")
apply_theme()
page_header("Organise spending", "Categories", "Keep only the categories you need available for new transactions.")


def refresh() -> None:
    st.cache_data.clear()
    st.rerun()


category_tab, subcategory_tab = st.tabs(["Add category", "Add subcategory"])

with category_tab:
    with st.form("add_category", clear_on_submit=True):
        name = st.text_input("Category name")
        submitted = st.form_submit_button("Add category", type="primary")

with subcategory_tab:
    with st.form("add_subcategory", clear_on_submit=True):
        subcategory_name = st.text_input("Subcategory name")
        category_rows = db.get_categories()
        parent_options = {row["name"]: row["id"] for row in category_rows}
        parent_label = st.selectbox("Category", list(parent_options))
        subcategory_submitted = st.form_submit_button("Add subcategory", type="primary")

if submitted:
    try:
        category = CategoryCreate(name=name)
        db.create_category(category.name)
        st.success("Category added.")
        refresh()
    except ValidationError as exc:
        for error in exc.errors():
            st.error(error["msg"])
    except Exception as exc:
        st.error(f"Could not add category: {exc}")

if subcategory_submitted:
    try:
        subcategory = CategoryCreate(name=subcategory_name)
        db.create_subcategory(subcategory.name, parent_options[parent_label])
        st.success("Subcategory added.")
        refresh()
    except ValidationError as exc:
        for error in exc.errors():
            st.error(error["msg"])
    except Exception as exc:
        st.error(f"Could not add subcategory: {exc}")

st.subheader("Available categories")
rows = db.get_categories()
if not rows:
    st.info("No categories yet.")
else:
    category_options = {row["name"]: row["id"] for row in rows}
    active_categories = [row["name"] for row in rows if row["is_active"]]
    with st.form("active_categories"):
        selected_categories = st.multiselect(
            "Choose the categories available in new transactions",
            list(category_options),
            default=active_categories,
        )
        active_submitted = st.form_submit_button("Save availability", type="primary")

    if active_submitted:
        selected_ids = {category_options[name] for name in selected_categories}
        for category_id in category_options.values():
            db.set_category_active(category_id, category_id in selected_ids)
        st.success("Category availability updated.")
        refresh()

with st.expander("View subcategories"):
    has_subcategories = False
    for category in db.get_categories():
        subcategories = db.get_subcategories(category["id"])
        if subcategories:
            has_subcategories = True
            names = ", ".join(subcategory["name"] for subcategory in subcategories)
            st.write(f"**{category['name']}** — {names}")
    if not has_subcategories:
        st.caption("No subcategories have been added yet.")
