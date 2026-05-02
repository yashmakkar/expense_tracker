import streamlit as st


st.set_page_config(page_title="Expense Tracker", layout="wide")


def main() -> None:
    st.title("Personal Expense Tracker")
    st.caption("Track expenses, income, trips, categories, and payment methods.")

    st.info("Use the sidebar to add transactions, manage master data, and view dashboards.")


if __name__ == "__main__":
    main()
