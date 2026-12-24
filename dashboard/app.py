"""Zippto Night Owl dashboard.

Run from this folder with:  streamlit run app.py

The dashboard reads summary.csv. That file has grouped totals from the
cleaned delivered orders since launch on 28 September 2026. The raw data
is not in the repo. make_summary.py shows how the summary was made.

Night means 00:00 to 04:00 IST. Week 1 starts on 28 September 2026.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")

# Load the grouped data. The path is relative to this file, so the app
# also works when Streamlit Cloud runs it from the repo root.
folder = Path(__file__).parent
data = pd.read_csv(folder / "summary.csv")
repeat = pd.read_csv(folder / "city_repeat.csv")

# Fixed facts from the cost sheet and the experiment assignment file.
PACKAGING_COST = 7          # rupees per order
STORE_COST_PER_NIGHT = 2300  # rupees per night store per night
NIGHT_STORES_PER_CITY = 4
ASSIGNED_USERS = {"free_delivery": 21098, "control": 20902}

st.title("Zippto Night Owl")
st.write(
    "Are late-night orders making or losing money? "
    "This dashboard uses cleaned delivered orders since launch "
    "on 28 September 2026. Night is 00:00 to 04:00 IST."
)

# ---------------- Filters ----------------
st.sidebar.header("Filters")

cities = ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
selected_cities = st.sidebar.multiselect("City", cities, default=cities)

hour_bands = ["00-04 Night", "04-12 Morning", "12-18 Afternoon", "18-24 Evening"]
selected_bands = st.sidebar.multiselect("Hour band", hour_bands, default=hour_bands)

weeks = [1, 2, 3, 4, 5, 6, 7, 8]
selected_weeks = st.sidebar.multiselect("Week since launch", weeks, default=weeks)

group_choice = st.sidebar.selectbox(
    "Experiment group",
    ["All users", "free_delivery", "control"],
)

# Keep only the rows that match the filters.
filtered = data[
    data["city"].isin(selected_cities)
    & data["hour_band"].isin(selected_bands)
    & data["week"].isin(selected_weeks)
].copy()
if group_choice != "All users":
    filtered = filtered[filtered["experiment_group"] == group_choice]

if filtered.empty or filtered["orders"].sum() == 0:
    st.warning("No orders match these filters. Please select at least one city, hour band and week.")
    st.stop()

# ---------------- Headline numbers ----------------
orders = filtered["orders"].sum()
net_gmv = filtered["gmv"].sum() + filtered["refund_gmv"].sum()  # refund GMV is negative
aov = filtered["gmv"].sum() / orders
on_time_percent = 100 * filtered["on_time_orders"].sum() / orders

# Margin before store cost is net revenue minus rider and packaging.
margin_before_store = (
    filtered["net_revenue"].sum()
    - filtered["rider_cost"].sum()
    - PACKAGING_COST * orders
)

# Night store cost is charged for every selected city, store and night,
# even if a store-night had no orders. One week has 7 nights.
night_orders = filtered.loc[filtered["is_night"], "orders"].sum()
store_cost = (
    len(selected_cities)
    * NIGHT_STORES_PER_CITY
    * 7
    * len(selected_weeks)
    * STORE_COST_PER_NIGHT
)
if night_orders == 0:
    store_cost = 0
margin_per_order = (margin_before_store - store_cost) / orders

st.subheader("Headline numbers for the selected filters")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Orders", f"{orders:,.0f}")
col2.metric("Net GMV (Rs)", f"{net_gmv:,.0f}")
col3.metric("AOV (Rs)", f"{aov:,.2f}")
col4.metric("Margin per order (Rs)", f"{margin_per_order:,.2f}")
col5.metric("On-time %", f"{on_time_percent:.2f}%")

st.caption(
    "Margin per order = net revenue (22% of GMV minus discount, plus delivery fee) "
    "minus rider cost, Rs 7 packaging and night store cost. "
    "With all filters selected, night margin is Rs -21.52 per order and day margin "
    "is Rs 97.17 per order. Select only the 00-04 Night band to see the night result."
)
if group_choice != "All users":
    st.caption(
        "Note: night store cost is for all night orders in the selected cities and weeks. "
        "So for one experiment group, compare the margin before store cost in the "
        "experiment section below."
    )

# ---------------- Night result by city ----------------
st.subheader("Night orders by city")
st.write(
    "Bengaluru is close to break-even at Rs -1.77 per night order. "
    "Hyderabad and Gurugram lose the most because each store gets few "
    "orders per night, so the fixed store cost is spread over fewer orders."
)

# Use all 8 weeks and both experiment groups for this city table.
night_data = data[data["is_night"]]
city_rows = []
for city in cities:
    part = night_data[night_data["city"] == city]
    city_orders = part["orders"].sum()
    city_margin_before_store = (
        part["net_revenue"].sum()
        - part["rider_cost"].sum()
        - PACKAGING_COST * city_orders
    )
    city_store_cost = NIGHT_STORES_PER_CITY * 56 * STORE_COST_PER_NIGHT
    city_rows.append(
        {
            "City": city,
            "Night orders": int(city_orders),
            "Orders per store-night": round(
                city_orders / (NIGHT_STORES_PER_CITY * 56), 2
            ),
            "AOV (Rs)": round(part["gmv"].sum() / city_orders, 2),
            "Margin per night order (Rs)": round(
                (city_margin_before_store - city_store_cost) / city_orders, 2
            ),
        }
    )
city_table = pd.DataFrame(city_rows)
st.dataframe(city_table, hide_index=True, use_container_width=True)

chart_data = city_table.set_index("City")[["Margin per night order (Rs)"]]
st.bar_chart(chart_data)

st.write("Night repeat rate by city, since launch:")
st.dataframe(repeat, hide_index=True, use_container_width=True)
st.caption(
    "Overall, 7,687 of 8,968 night customers ordered 2 or more times. "
    "The repeat rate is 85.72%, so night users do come back."
)

# ---------------- Experiment result by week ----------------
st.subheader("Free delivery experiment by week")
st.write(
    "Free delivery gave 14.85% more night orders per assigned user over "
    "8 weeks. But the lift fell every few weeks and reached -0.03% in "
    "week 8. So the effect faded with time."
)

experiment_rows = []
for week in weeks:
    part = night_data[night_data["week"] == week]
    free_orders = part.loc[
        part["experiment_group"] == "free_delivery", "orders"
    ].sum()
    control_orders = part.loc[part["experiment_group"] == "control", "orders"].sum()
    free_per_user = free_orders / ASSIGNED_USERS["free_delivery"]
    control_per_user = control_orders / ASSIGNED_USERS["control"]
    experiment_rows.append(
        {
            "Week": week,
            "Free delivery orders per user": round(free_per_user, 4),
            "Control orders per user": round(control_per_user, 4),
            "Lift %": round(100 * (free_per_user / control_per_user - 1), 2),
        }
    )
experiment_table = pd.DataFrame(experiment_rows)
st.dataframe(experiment_table, hide_index=True, use_container_width=True)
st.line_chart(experiment_table.set_index("Week")[["Lift %"]])

# ---------------- Scenario checker ----------------
st.subheader("Scenario checker: fewer night stores")
st.write(
    "Pick a city and change the number of night stores. This check keeps "
    "the same total night orders and the same margin before store cost. "
    "Only the store cost changes. In real life, some orders may be lost "
    "if a store is far away, so treat this as a simple check."
)

scenario_city = st.selectbox("City for scenario", ["Hyderabad", "Gurugram", "Bengaluru", "Mumbai"])
scenario_stores = st.slider("Night stores in this city", 1, 4, 2)
scenario_fee = st.slider("Delivery fee charged to every night order (Rs)", 0, 25, 25)

part = night_data[night_data["city"] == scenario_city]
scenario_orders = part["orders"].sum()
scenario_margin_before_store = (
    part["net_revenue"].sum()
    - part["rider_cost"].sum()
    - PACKAGING_COST * scenario_orders
)
# Today only the control group pays Rs 25, so the average fee is lower.
# Charging every order the selected fee adds the difference per order.
average_fee_today = part["delivery_fee"].sum() / scenario_orders
fee_gain_per_order = scenario_fee - average_fee_today

scenario_store_cost = scenario_stores * 56 * STORE_COST_PER_NIGHT
scenario_margin = (
    scenario_margin_before_store
    + fee_gain_per_order * scenario_orders
    - scenario_store_cost
) / scenario_orders
orders_per_store_night = scenario_orders / (scenario_stores * 56)

col1, col2, col3 = st.columns(3)
col1.metric("Orders per store-night", f"{orders_per_store_night:.2f}")
col2.metric("Store cost per order (Rs)", f"{scenario_store_cost / scenario_orders:.2f}")
col3.metric("Margin per night order (Rs)", f"{scenario_margin:.2f}")

st.caption(
    "Example: Hyderabad with 2 stores instead of 4 gives about 45.19 orders "
    "per store-night. That is close to Bengaluru today at 44.96. "
    "With the current average fee, Hyderabad margin improves from Rs -52.14 "
    "to about Rs -1.24 per order. Set the fee slider to 12 to see a result "
    "close to today's average fee."
)

st.subheader("How to read this dashboard")
st.write(
    "Night delivery is not losing money in the same way in every city. "
    "The main problem is low orders per store in Hyderabad and Gurugram. "
    "Free delivery helped at first but the lift faded to zero by week 8. "
    "So the decision should be city by city and free delivery should not "
    "be permanent for everyone."
)
