
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    create_database,
    add_transaction,
    get_transactions,
    delete_transaction
)

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide"
)
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    [data-testid="stMetric"] {
        background-color: #f0f2f6 !important;
        padding: 15px !important;
        border-radius: 10px !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p {
        color: #000000 !important;
    }

    h1 {
        font-size: 28px !important;
    }

    @media (max-width: 600px) {
        h1 {
            font-size: 23px !important;
        }
    }
</style>
""", unsafe_allow_html=True)

create_database()

st.sidebar.title("💰 Expense Tracker")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Transaction", "Analytics"]
)

transactions = get_transactions()

income = sum(t[2] for t in transactions if t[1] == "Income")
expense = sum(t[2] for t in transactions if t[1] == "Expense")
balance = income - expense

st.title("💰 My Expense Tracker")

# DASHBOARD
if page == "Dashboard":

    st.subheader("📊 Financial Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Income", f"₹{income:,.2f}")
    col2.metric("Total Expense", f"₹{expense:,.2f}")
    col3.metric("Balance", f"₹{balance:,.2f}")

    st.divider()
    st.subheader("📋 Transaction History")

    if transactions:
        for t in transactions:
            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(
                    f"**{t[1]}** | ₹{t[2]:,.2f} | "
                    f"{t[3]} | {t[4]} | 📅 {t[5]}"
                )

            with col2:
                if st.button("🗑️ Delete", key=f"delete_{t[0]}"):
                    delete_transaction(t[0])
                    st.rerun()
    else:
        st.info("No transactions added yet.")

# ADD TRANSACTION
elif page == "Add Transaction":

    st.subheader("➕ Add New Transaction")

    with st.form("transaction_form"):

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"]
        )

        amount = st.number_input(
            "Enter Amount (₹)",
            min_value=1.0,
            step=100.0
        )

        category = st.selectbox(
            "Category",
            ["Salary", "Food", "Shopping", "Travel", "Bills", "Other"]
        )

        description = st.text_input("Description")

        transaction_date = st.date_input("Transaction Date")

        submit = st.form_submit_button("Add Transaction")

        if submit:
            add_transaction(
                transaction_type,
                amount,
                category,
                description,
                str(transaction_date)
            )

            st.success("Transaction added successfully!")
            st.rerun()

# ANALYTICS
elif page == "Analytics":

    st.subheader("📊 Expense Analytics")

    expense_data = [
        {"Category": t[3], "Amount": t[2]}
        for t in transactions
        if t[1] == "Expense"
    ]

    if expense_data:
        df = pd.DataFrame(expense_data)

        category_expense = (
            df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category_expense,
            names="Category",
            values="Amount",
            title="Category-wise Expense Distribution",
            hole=0.4
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Add an expense to view the Pie Chart.")

    st.subheader("📊 Income vs Expense Comparison")

    comparison_data = pd.DataFrame({
        "Type": ["Income", "Expense"],
        "Amount": [income, expense]
    })

    fig2 = px.bar(
        comparison_data,
        x="Type",
        y="Amount",
        color="Type",
        title="Total Income vs Total Expense",
        text="Amount"
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.subheader("📅 Monthly Expense Analysis")

    expense_records = [
        {"Date": t[5], "Amount": t[2]}
        for t in transactions
        if t[1] == "Expense" and t[5]
    ]

    if expense_records:
        monthly_df = pd.DataFrame(expense_records)

        monthly_df["Date"] = pd.to_datetime(
            monthly_df["Date"]
        )

        monthly_df["Month"] = (
            monthly_df["Date"].dt.strftime("%Y-%m")
        )

        monthly_summary = (
            monthly_df.groupby("Month")["Amount"]
            .sum()
            .reset_index()
        )

        fig3 = px.bar(
            monthly_summary,
            x="Month",
            y="Amount",
            title="Month-wise Expense",
            text_auto=True
        )

        st.plotly_chart(fig3, use_container_width=True)

    else:
        st.info("Add expenses with dates to view monthly analysis.")
