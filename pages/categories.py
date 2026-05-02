from pydantic import ValidationError
import streamlit as st

import db
from models import CategoryCreate


st.set_page_config(page_title="Categories", layout="wide")
st.title("Category Management")


def refresh() -> None:
    st.cache_data.clear()
    st.rerun()


with st.form("add_category", clear_on_submit=True):
    name = st.text_input("Category name")
    submitted = st.form_submit_button("Add category", type="primary")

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

st.subheader("Categories")
rows = db.get_categories()
if not rows:
    st.info("No categories yet.")
else:
    for row in rows:
        cols = st.columns([3, 1, 1])
        cols[0].write(row["name"])
        cols[1].write("Active" if row["is_active"] else "Inactive")
        action = "Disable" if row["is_active"] else "Enable"
        if cols[2].button(action, key=f"category-{row['id']}"):
            db.set_category_active(row["id"], not row["is_active"])
            refresh()
