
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
    .stApp {
        background-color: #f8fafc;
        color: #1e293b;
    }

    .block-container {
        padding: 2rem 1rem;
        max-width: 1200px;
    }

    [data-testid="stMetric"] {
        background-color: white !important;
        padding: 22px !important;
        border-radius: 14px !important;
        border: 1px solid #e2e8f0;
        box-shadow: 0 3px 10px rgba(0,0,0,0.05);
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p {
        color: #0f172a !important;
    }

    h1, h2, h3 {
        color: #1e293b !important;
    }

    [data-testid="stSidebar"] {
        background-color: #eaf0ff;
    }

    .stButton button,
    .stFormSubmitButton button {
        background-color: #2563eb;
        color: white;
        border-radius: 8px;
        border: none;
    }
    /* Form Labels */
[data-testid="stWidgetLabel"] p,
.stTextInput label,
.stNumberInput label,
.stSelectbox label,
.stDateInput label {
    color: #1e293b !important;
    font-weight: 600 !important;
}

/* Input Fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: white !important;
    color: #1e293b !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
}

/* Select Box */
.stSelectbox div[data-baseweb="select"] > div {
    background-color: white !important;
    color: #1e293b !important;
    border-color: #cbd5e1 !important;
}

/* Sidebar Text */
[data-testid="stSidebar"] * {
    color: #1e293b;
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

        header = st.columns([1.5, 1, 1.2, 1.2, 1])

        header[0].markdown("**Date**")
        header[1].markdown("**Type**")
        header[2].markdown("**Category**")
        header[3].markdown("**Amount**")
        header[4].markdown("**Action**")

        st.divider()

        for t in transactions:
            row = st.columns([1.5, 1, 1.2, 1.2, 1])

            row[0].write(
                t[5] if t[5] and t[5] != "None" else "Not available"
            )

            if t[1] == "Income":
                row[1].markdown("🟢 Income")
            else:
                row[1].markdown("🔴 Expense")

            row[2].write(t[3])
            row[3].write(f"₹{t[2]:,.2f}")

            if row[4].button("🗑️", key=f"delete_{t[0]}"):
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
