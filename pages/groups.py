from pydantic import ValidationError
import streamlit as st

import db
from models import GroupCreate
from ui import apply_theme, page_header


st.set_page_config(page_title="Groups", layout="wide")
apply_theme()
page_header("Shared context", "Groups", "Create groups for trips, events, households, or any spending you want to track together.")


def refresh() -> None:
    st.cache_data.clear()
    st.rerun()


with st.form("add_group", clear_on_submit=True):
    name = st.text_input("Group name")
    group_type = st.text_input("Type", placeholder="Trip, event, household")
    submitted = st.form_submit_button("Add group", type="primary")

if submitted:
    try:
        group = GroupCreate(name=name, type=group_type)
        db.create_group(group.name, group.type)
        st.success("Group added.")
        refresh()
    except ValidationError as exc:
        for error in exc.errors():
            st.error(error["msg"])
    except Exception as exc:
        st.error(f"Could not add group: {exc}")

st.subheader("Your groups")
rows = db.get_groups()
if not rows:
    st.info("No groups yet.")
else:
    st.dataframe(rows, use_container_width=True, hide_index=True)

    with st.expander("Edit or delete group"):
        selected = st.selectbox("Group", rows, format_func=lambda row: row["name"])
        new_name = st.text_input("Name", selected["name"])
        new_type = st.text_input("Type", selected["type"] or "")
        left, right = st.columns(2)
        if left.button("Update group", type="primary"):
            try:
                group = GroupCreate(name=new_name, type=new_type)
                db.update_group(selected["id"], group.name, group.type)
                refresh()
            except ValidationError as exc:
                for error in exc.errors():
                    st.error(error["msg"])
        if right.button("Delete group"):
            try:
                db.delete_group(selected["id"])
                refresh()
            except Exception as exc:
                st.error(f"Could not delete group. It may be used by expenses. {exc}")
