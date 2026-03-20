import streamlit as st
import pandas as pd
import requests
from datetime import datetime

# Configuration
API_URL = "http://127.0.0.1:8000"
DB_COLUMNS = ["category", "amount", "priority_level", "payment_type", "purchase_channel"]

CATEGORIES = ["Foods & Dinning", "Bills & Utilies", "Auto & Transport", "Personal Care", "Shopping", "Gift & Donation", "Health & Fitness", "Education", "Entertainment"]
PRIORITIES = ["Want", "Need"]
PAYMENT_TYPES = ["Credit Card", "Debit Card", "Cash"]
CHANNELS = ["In-Store", "Online"]

st.set_page_config(page_title="Track Spending", layout="wide")
st.title("Track Spending System")

tab_view, tab_insert, tab_analytics = st.tabs(["View", "Insert", "Analytics"])

# --- VIEW TAB ---
with tab_view:
    st.header("Spending")
    col1, _ = st.columns([1, 3])
    with col1:
        selected_date_obj = st.date_input("Select Date", value=datetime(2025, 2, 25), key="view_date")

        # Format the date to "2025-02-25"
        formatted_date = selected_date_obj.strftime("%Y-%m-%d")

    st.subheader(f"Transactions for {formatted_date}")

    try:
        # FIX: Put the date directly in the URL path to match your working link
        # This creates: http://127.0.0.1:8000/spending/2025-02-25
        response = requests.get(f"{API_URL}/spending/{formatted_date}")

        if response.status_code == 200:
            data = response.json()

            # If data is not empty, display it
            if data:
                df_view = pd.DataFrame(data)
                df_view['amount'] = df_view['amount'].apply(lambda x: f"${x:,.2f}")
                # Ensure columns match your DB table for a clean look
                st.dataframe(df_view[DB_COLUMNS], width="stretch")
        elif response.status_code == 404:
            # Silence if no data found
            pass
        else:
            st.error(f"Backend Error: {response.status_code}")

    except requests.exceptions.ConnectionError:
        st.warning("Connection failed. Ensure FastAPI is running.")

# --- INSERT TAB ---
with tab_insert:
    st.header("Add Spending")

    # 1. Date Field at the top
    selected_date = st.date_input("Entry Date", value=datetime(2025, 2, 25), key="ins_date")
    formatted_date = selected_date.strftime("%Y-%m-%d")

    # 2. Header Row
    h_col1, h_col2, h_col3, h_col4, h_col5 = st.columns([1.5, 2, 1.5, 1.5, 1.5])
    h_col1.write("**Amount**")
    h_col2.write("**Category**")
    h_col3.write("**Priority**")
    h_col4.write("**Payment**")
    h_col5.write("**Channel**")

    # 3. Generating 15 rows of input fields
    all_entries = []

    for i in range(5):
        # Using a container to keep rows tight
        with st.container():
            c1, c2, c3, c4, c5 = st.columns([1.5, 2, 1.5, 1.5, 1.5])

            # Amount with +/- step (Number Input)
            amount = c1.number_input(f"Amount {i}", label_visibility="collapsed", min_value=0.0, step=1.0,
                                     key=f"amt_{i}")

            # Dropdowns
            cat = c2.selectbox(f"Cat {i}", options=CATEGORIES, label_visibility="collapsed", key=f"cat_{i}")
            prio = c3.selectbox(f"Prio {i}", options=PRIORITIES, label_visibility="collapsed", key=f"prio_{i}")
            pay = c4.selectbox(f"Pay {i}", options=PAYMENT_TYPES, label_visibility="collapsed", key=f"pay_{i}")
            chan = c5.selectbox(f"Chan {i}", options=CHANNELS, label_visibility="collapsed", key=f"chan_{i}")

            # Collect data if amount is entered
            if amount > 0:
                all_entries.append({
                    "date": formatted_date,
                    "amount": amount,
                    "category": cat,
                    "priority_level": prio,
                    "payment_type": pay,
                    "purchase_channel": chan
                })

    # 4. Submit Button
    if st.button("Submit All Transactions", type="primary"):
        if all_entries:
            try:
                response = requests.post(f"{API_URL}/spending/{formatted_date}", json=all_entries)
                if response.status_code in [200, 201]:
                    st.success(f"Successfully saved {len(all_entries)} transactions!")
                else:
                    st.error(f"Error saving: {response.text}")
            except Exception as e:
                st.error(f"Could not connect to backend: {e}")
        else:
            st.warning("Please enter an amount for at least one row.")

# --- ANALYTICS TAB ---
with tab_analytics:
    st.header("Spending Analytics")

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=datetime(2025, 2, 1), key="ana_start_final_v8")
    with col2:
        end_date = st.date_input("End Date", value=datetime(2025, 2, 25), key="ana_end_final_v8")

    if start_date >= end_date:
        st.error("Error: Start Date must be before End Date.")
    else:
        try:
            s_str = start_date.strftime("%Y-%m-%d")
            e_str = end_date.strftime("%Y-%m-%d")

            response = requests.get(f"{API_URL}/analytics/{s_str}/{e_str}")

            if response.status_code == 200:
                data = response.json()

                if data:
                    # 1. Flatten the JSON dictionary into rows
                    rows = []
                    for category, values in data.items():
                        rows.append({
                            "category": category,
                            "total_amount": values.get("total", 0),
                            "percentage": values.get("percentage", 0)
                        })

                    # Create numeric DataFrame for calculations and charts
                    df_analytics = pd.DataFrame(rows)
                    df_analytics['total_amount'] = pd.to_numeric(df_analytics['total_amount'], errors='coerce')

                    st.divider()

                    # 2. Summary Table
                    st.subheader(f"Spending Summary: {s_str} to {e_str}")

                    display_df = df_analytics.copy()
                    display_df['percentage'] = display_df['percentage'].apply(lambda x: f"{x:.2f}%")
                    display_df['total_amount_fmt'] = display_df['total_amount'].apply(lambda x: f"${x:,.2f}")

                    # Reorganize and rename for display
                    table_to_show = display_df[["category", "total_amount_fmt", "percentage"]]
                    table_to_show.columns = ["Category", "Total Spending", "Percentage"]

                    st.dataframe(table_to_show, use_container_width=True, hide_index=True)

                    # --- NEW: Line Chart added between Table and Grand Total ---
                    st.subheader("Visual Breakdown")
                    st.line_chart(data=df_analytics, x="category", y="total_amount")

                    st.divider()

                    # 3. Grand Total Metric
                    total_all = df_analytics['total_amount'].sum()
                    st.metric("Grand Total", f"${total_all:,.2f}")

                else:
                    st.info("No records found for this range.")
            else:
                st.error(f"Backend Error: {response.status_code}")

        except Exception as e:
            st.error(f"UI Processing Error: {e}")