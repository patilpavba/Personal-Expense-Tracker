import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date
from database import (
    create_table,
    add_expense,
    get_expenses,
    delete_expense
)

# Page configuration
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database table
create_table()

# Application title
st.title("💰 Personal Expense Tracker")
st.write("Manage your daily expenses easily.")

# Sidebar
st.sidebar.header("Navigation")

page = st.sidebar.radio(
    "Choose a page",
    ["Dashboard", "Add Expense", "View Expenses"]
)

# Get expense data
def load_data():
    records = get_expenses()

    columns = [
        "ID", "Date", "Category",
        "Amount", "Description"
    ]

    return pd.DataFrame(records, columns=columns)


# Dashboard page
if page == "Dashboard":

    st.header("Expense Dashboard")

    df = load_data()

    if df.empty:
        st.info("No expenses added yet. Start by adding an expense.")

    else:
        total = df["Amount"].sum()
        count = len(df)
        average = df["Amount"].mean()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Expenses", f"₹{total:,.2f}")
        col2.metric("Total Transactions", count)
        col3.metric("Average Expense", f"₹{average:,.2f}")

        st.subheader("Expenses by Category")

        category_data = (
            df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category_data,
            names="Category",
            values="Amount",
            title="Category-wise Expenses"
        )

        st.plotly_chart(fig, use_container_width=True)
        # Monthly Expense Analysis
        st.subheader("Monthly Expense Analysis")

        monthly_data = df.copy()

        monthly_data["Date"] = pd.to_datetime(
            monthly_data["Date"],
            errors="coerce"
        )

        monthly_data = monthly_data.dropna(
            subset=["Date"]
        )

        monthly_data["Month"] = (
            monthly_data["Date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_summary = (
            monthly_data.groupby("Month")["Amount"]
            .sum()
            .reset_index()
        )

        if not monthly_summary.empty:

            monthly_fig = px.bar(
                monthly_summary,
                x="Month",
                y="Amount",
                title="Monthly Spending Analysis",
                labels={
                    "Month": "Month",
                    "Amount": "Total Expense (₹)"
                }
            )

            st.plotly_chart(
                monthly_fig,
                use_container_width=True
            )

        st.subheader("Recent Expenses")

        st.dataframe(
            df.head(5),
            use_container_width=True,
            hide_index=True
        )


# Add expense page
elif page == "Add Expense":

    st.header("Add New Expense")

    with st.form("expense_form"):

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        category = st.selectbox(
            "Category",
            [
                "Food",
                "Travel",
                "Shopping",
                "Education",
                "Bills",
                "Entertainment",
                "Health",
                "Other"
            ]
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=10.0
        )

        description = st.text_input(
            "Description",
            placeholder="Enter expense details"
        )

        submitted = st.form_submit_button("Save Expense")

        if submitted:

            if amount <= 0:
                st.error("Please enter an amount greater than zero.")

            else:
                try:
                    add_expense(
                        str(expense_date),
                        category,
                        amount,
                        description
                    )

                    st.success("Expense added successfully!")

                except Exception as error:
                    st.error(f"Unable to save expense: {error}")


# View expenses page
elif page == "View Expenses":

    st.header("All Expenses")

    df = load_data()

    if df.empty:
        st.info("No expenses available.")

    else:
        categories = ["All"] + sorted(
            df["Category"].unique().tolist()
        )

        selected_category = st.selectbox(
            "Filter by Category",
            categories
        )

        if selected_category != "All":
            df = df[
                df["Category"] == selected_category
            ]

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        # Download Expenses as CSV
        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Expenses as CSV",
            data=csv,
            file_name="expenses.csv",
            mime="text/csv"
        )

        # Date Filter
        st.subheader("Filter Expenses by Date")

        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce"
        )

        valid_dates = df["Date"].dropna()

        if not valid_dates.empty:

            start_date = st.date_input(
                "Start Date",
                value=valid_dates.min().date()
            )

            end_date = st.date_input(
                "End Date",
                value=valid_dates.max().date()
            )

            filtered_df = df[
                (df["Date"].dt.date >= start_date) &
                (df["Date"].dt.date <= end_date)
            ]

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No expenses available.")

            # Monthly Expense Summary
    st.subheader("Monthly Expense Summary")

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    monthly_expenses = (
        df.dropna(subset=["Date"])
        .groupby(df["Date"].dt.to_period("M"))["Amount"]
        .sum()
        .reset_index()
    )

    monthly_expenses["Date"] = (
        monthly_expenses["Date"].astype(str)
    )

    monthly_expenses.columns = [
        "Month",
        "Total Expenses"
    ]

    st.dataframe(
        monthly_expenses,
        use_container_width=True,
        hide_index=True
    )

st.subheader("Delete Expense")

expense_id = st.number_input(
"Enter Expense ID",
min_value=1,
step=1
)

if st.button("Delete Selected Expense"):
        try:
            delete_expense(int(expense_id))
            st.success("Delete request completed.")
            st.rerun()
        except Exception as error:
            st.error(f"Unable to delete expense: {error}")