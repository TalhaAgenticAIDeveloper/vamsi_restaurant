import streamlit as st
from db import run_query, execute_query
from llm import generate_sql_query, suggest_restaurants
from transformations import parse_restaurant_results
from datetime import datetime

st.set_page_config(page_title="Food Ordering System", layout="centered")

# ===============================
# Sidebar for Navigation
# ===============================
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["🍲 Food Ordering", "📋 User Queries Dashboard"])
total = ""
# ===============================
# PAGE 1: Food Ordering
# ===============================
if page == "🍲 Food Ordering":
    st.title("🍲 Food Ordering Assistant")

    user_input = st.text_input("What do you want to order?")

    if user_input:
        # Store user input in DB
        execute_query(
            "INSERT INTO user_queries (query_text) VALUES (%s)",
            (user_input,)
        )

        with st.spinner("Searching best options for you... 🍽️"):
            sql = generate_sql_query(user_input)
            st.write(sql)
            if not sql:
                st.info("Sorry, no matching query found for your input.")
            else:
                results = run_query(sql)
                abc = parse_restaurant_results(results)
                restaurant = suggest_restaurants(user_input,abc)
                # st.json(abc)
                st.write(restaurant)

                # for restaurant, dishes in abc.items():
                #     st.header(f"Restaurant: {restaurant}")
                    
                #     # Group dishes by item_name to avoid duplicates
                #     dishes_by_name = {}
                #     for dish in dishes:
                #         name = dish["item_name"]
                #         if name not in dishes_by_name:
                #             dishes_by_name[name] = []
                #         dishes_by_name[name].append(dish)
                    
                #     for dish_name, variants in dishes_by_name.items():
                #         st.subheader(dish_name)
                        
                #         for v in variants:
                #             st.write(f"- **Size:** {v.get('item_size', 'N/A')} , **Price:** {v.get('price', 'N/A')}  ")
                #             st.write(f"-  **Budget Tier:** {v.get('budget_tier', 'N/A')}")
                        
                #             # st.write(f"  **Dietary Guidance:** {v.get('dietary_guidance', 'N/A')}")
                #             st.write("---")  # Separator between variants

# ===============================
# PAGE 2: User Queries Dashboard
# ===============================
elif page == "📋 User Queries Dashboard":
    st.title("📋 User Queries Dashboard")

    filter_type = st.radio("Filter by:", ("Date", "Month", "Year"))

    query_sql = "SELECT * FROM user_queries WHERE 1=1"
    params = []

    if filter_type == "Date":
        selected_date = st.date_input("Select a date")
        if selected_date:
            query_sql += " AND query_date = %s"
            params.append(selected_date)

    elif filter_type == "Month":
        selected_month = st.selectbox(
            "Select month",
            list(range(1, 13)),
            format_func=lambda x: datetime(1900, x, 1).strftime('%B')
        )
        selected_year = st.number_input("Enter year", min_value=2000, max_value=2100, value=datetime.now().year)
        query_sql += " AND EXTRACT(MONTH FROM query_date) = %s AND EXTRACT(YEAR FROM query_date) = %s"
        params.extend([selected_month, selected_year])

    elif filter_type == "Year":
        selected_year = st.number_input("Enter year", min_value=2000, max_value=2100, value=datetime.now().year)
        query_sql += " AND EXTRACT(YEAR FROM query_date) = %s"
        params.append(selected_year)

    query_sql += " ORDER BY query_date DESC"

    results = run_query(query_sql, params)

    if results:
        st.success(f"Found {len(results)} queries")
        for row in results:
            st.write(f"- **Date:** {row['query_date']}  |  **Query:** {row['query_text']}")
    else:
        st.info("No queries found for the selected filter.")










