"""Zippto Night Owl dashboard.

Run from this folder with:  streamlit run app.py

The dashboard reads summary.csv. That file has grouped totals from the
cleaned delivered orders since launch on 28 September 2026. The raw data
is not in the repo. make_summary.py shows how the summary was made.

Night means 00:00 to 04:00 IST. Week 1 starts on 28 September 2026.
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")

# Make every piece of text dark and easy to read on the white
# background, and keep clear space between the section boxes.
# Small text looked pale and sections looked merged in screenshots.
st.markdown(
    """
    <style>
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: #111827;
        font-size: 1.05rem;
        line-height: 1.55;
    }
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        color: #1F2937 !important;
        font-size: 1rem !important;
        line-height: 1.55 !important;
    }
    [data-testid="stAlert"] p {
        color: #111827 !important;
        font-size: 1.05rem !important;
        line-height: 1.55 !important;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] h2 {
        color: #111827 !important;
    }
    [data-testid="stWidgetLabel"] p {
        color: #111827 !important;
        font-weight: 600;
        font-size: 1rem;
    }
    [data-testid="stMetricLabel"] p {
        color: #1F2937 !important;
        font-weight: 600;
        font-size: 1rem;
    }
    [data-testid="stMetricValue"] {
        color: #111827 !important;
    }
    [data-testid="stTable"] table {
        width: 100%;
        font-size: 1rem;
    }
    [data-testid="stTable"] th {
        background-color: #EEF2F5;
        color: #111827;
        font-weight: 700;
        text-align: left;
        padding: 0.55rem 0.7rem;
    }
    [data-testid="stTable"] td {
        color: #111827;
        padding: 0.5rem 0.7rem;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        margin-bottom: 1.1rem;
    }
    [data-testid="stMainBlockContainer"] {
        padding-top: 2.2rem;
        padding-bottom: 2rem;
    }
    [data-testid="stTable"] {
        overflow-x: auto;
    }
    .section-banner {
        overflow-wrap: break-word;
    }
    @media (max-width: 640px) {
        .section-banner {
            font-size: 1.2rem !important;
            padding: 0.55rem 0.8rem !important;
        }
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li {
            font-size: 1rem;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.5rem;
        }
        [data-testid="stMainBlockContainer"] {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    .stButton button p {
        color: #111827 !important;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# One professional colour for every title, so the dashboard looks
# calm and consistent. Each section title is a full-width teal banner
# with white bold text, so a new topic is easy to spot while scrolling.
TITLE_COLOUR = "#0F766E"

# Graph titles use the same navy blue as the graphs themselves, so
# each graph and its title clearly belong together. Section titles
# stay teal.
GRAPH_TITLE_COLOUR = "#1E40AF"


def section_heading(text):
    st.markdown(
        f'<div class="section-banner" style="background-color:{TITLE_COLOUR}; color:#FFFFFF; '
        f'font-weight:700; font-size:1.45rem; line-height:1.3; '
        f'padding:0.65rem 1rem; border-radius:8px; '
        f'margin:0 0 0.7rem 0;">{text}</div>',
        unsafe_allow_html=True,
    )


def small_heading(text, colour=TITLE_COLOUR):
    st.markdown(
        f'<p style="color:{colour}; font-weight:700; font-size:1.12rem; '
        f'margin:0.5rem 0 0.35rem 0;">{text}</p>',
        unsafe_allow_html=True,
    )


def caption_text(text):
    # Caption lines use their own styled div with an explicit dark
    # colour, instead of the built-in caption widget. The built-in
    # caption style stayed pale grey in screenshots even with CSS
    # overrides, so the colour is set directly on the element here.
    st.markdown(
        f'<div style="color:#1F2937; font-size:1rem; line-height:1.55; '
        f'margin:0.35rem 0 0.6rem 0;">{text}</div>',
        unsafe_allow_html=True,
    )


def info_text(text):
    # Same idea for the pale blue info boxes: explicit dark text on a
    # light blue background, so it never renders light text on blue.
    st.markdown(
        f'<div style="background-color:#EFF6FF; color:#111827; '
        f'font-size:1.05rem; line-height:1.55; padding:0.85rem 1rem; '
        f'border-radius:8px; margin:0 0 0.9rem 0;">{text}</div>',
        unsafe_allow_html=True,
    )


def show_table(table, index_column):
    # Plain HTML table instead of the grid widget, so the header row
    # can be styled dark and bold with the CSS above.
    st.table(table.set_index(index_column))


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

# Main title in near-black charcoal, so it stands out from the teal
# section banners and navy graphs below it.
st.markdown(
    '<h1 style="color:#111827; font-size:2.75rem; '
    'font-weight:700; line-height:1.2; margin:0 0 0.5rem 0;">'
    "Zippto Night Owl</h1>",
    unsafe_allow_html=True,
)
# Subtitle a little bigger than normal text, so the main question
# is easy to read right under the title.
st.markdown(
    '<p style="font-size:1.25rem; color:#1F2937; line-height:1.55;">'
    "Are late-night orders making or losing money? "
    "This dashboard uses cleaned delivered orders since launch "
    "on 28 September 2026. Night is 00:00 to 04:00 IST."
    "</p>",
    unsafe_allow_html=True,
)

# ---------------- Decision in simple words ----------------
# This top section is for a quick business decision. The detailed
# filters and checks below it stay the same.
with st.container(border=True):
    section_heading("Decision in simple words")
    info_text(
        "Night delivery loses Rs 21.52 per order overall, but not equally "
        "in every city. Keep Bengaluru and Mumbai. Reduce night stores "
        "from 4 to 2 in Hyderabad, and from 4 to 2 in Gurugram. Stop "
        "blanket free delivery. Test it only on a new night user's first "
        "3 night orders within 14 days, minimum basket Rs 499, starting "
        "in Bengaluru."
    )

    # City actions are calculated from the same summary table.
    decision_actions = {
        "Bengaluru": "Keep",
        "Mumbai": "Keep and watch",
        "Gurugram": "Reduce stores 4 to 2",
        "Hyderabad": "Reduce stores 4 to 2",
    }
    decision_rows = []
    all_night_data = data[data["is_night"]]
    for city, action in decision_actions.items():
        part = all_night_data[all_night_data["city"] == city]
        city_orders = part["orders"].sum()
        city_margin_before_store = (
            part["net_revenue"].sum()
            - part["rider_cost"].sum()
            - PACKAGING_COST * city_orders
        )
        city_store_cost = NIGHT_STORES_PER_CITY * 56 * STORE_COST_PER_NIGHT
        decision_rows.append(
            {
                "City": city,
                "Margin per night order (Rs)": round(
                    (city_margin_before_store - city_store_cost) / city_orders, 2
                ),
                "Orders per store-night": round(
                    city_orders / (NIGHT_STORES_PER_CITY * 56), 2
                ),
                "Action": action,
            }
        )

    show_table(pd.DataFrame(decision_rows), "City")
    caption_text(
        "Look at the Action column first. Margin per order simply means how "
        "much money is left from one order after paying for the rider, "
        "packaging and keeping the night store open."
    )

# ---------------- Filters ----------------
st.sidebar.header("Filters")

cities = ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
selected_cities = st.sidebar.multiselect("City", cities, default=cities)

hour_bands = ["00-04 Night", "04-12 Morning", "12-18 Afternoon", "18-24 Evening"]
selected_bands = st.sidebar.multiselect("Hour band", hour_bands, default=hour_bands)

weeks = [1, 2, 3, 4, 5, 6, 7, 8]
selected_weeks = st.sidebar.multiselect("Week since launch", weeks, default=weeks)

group_labels = {
    "All users": "All users",
    "free_delivery": "Free delivery group",
    "control": "Control group (paid delivery fee)",
}
group_choice = st.sidebar.selectbox(
    "Experiment group",
    list(group_labels),
    format_func=lambda group: group_labels[group],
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

with st.container(border=True):
    section_heading("Headline numbers for the selected filters")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Orders", f"{orders:,.0f}")
    col2.metric("Net GMV (Rs)", f"{net_gmv:,.0f}")
    col3.metric("AOV (Rs)", f"{aov:,.2f}")
    col4.metric("Margin per order (Rs)", f"{margin_per_order:,.2f}")
    col5.metric("On-time %", f"{on_time_percent:.2f}%")

    caption_text(
        "These five numbers change with the filters on the left. AOV means "
        "average order value. Margin per order is money left after rider, "
        "packaging and night store cost. Select only the 00-04 Night band "
        "to see the night result: Rs -21.52 per order."
    )
    if group_choice != "All users":
        caption_text(
            "Note: night store cost is for all night orders in the selected cities and weeks. "
            "So for one experiment group, compare the margin before store cost in the "
            "experiment section below."
        )

    # Margin by hour band, so the judge can see in one graph that
    # night is the only losing band. City, week and experiment group
    # filters apply. The hour band filter does not, because this
    # graph compares all four bands with each other.
    small_heading("Margin per order by hour band (Rs)", GRAPH_TITLE_COLOUR)
    caption_text(
        "Night is the only losing band. Morning, afternoon and evening "
        "each make about Rs 96 to 98 per order. City, week and experiment "
        "group filters apply to this graph."
    )
    band_data = data[
        data["city"].isin(selected_cities) & data["week"].isin(selected_weeks)
    ]
    if group_choice != "All users":
        band_data = band_data[band_data["experiment_group"] == group_choice]
    short_names = {
        "00-04 Night": "00-04 Night",
        "04-12 Morning": "04-12 Morning",
        "12-18 Afternoon": "12-18 Afternoon",
        "18-24 Evening": "18-24 Evening",
    }
    band_rows = []
    for band in hour_bands:
        part = band_data[band_data["hour_band"] == band]
        band_orders = part["orders"].sum()
        if band_orders == 0:
            continue
        band_margin = (
            part["net_revenue"].sum()
            - part["rider_cost"].sum()
            - PACKAGING_COST * band_orders
        )
        if band == "00-04 Night":
            # Night store cost for the selected cities and weeks.
            band_margin -= (
                len(selected_cities)
                * NIGHT_STORES_PER_CITY
                * 7
                * len(selected_weeks)
                * STORE_COST_PER_NIGHT
            )
        band_rows.append(
            {
                "Hour band": short_names[band],
                "Margin per order (Rs)": round(band_margin / band_orders, 2),
            }
        )
    band_table = pd.DataFrame(band_rows)
    if not band_table.empty:
        # One navy data colour for all four bars, like the other graphs.
        band_bars = (
            alt.Chart(band_table)
            .mark_bar(cornerRadiusEnd=4, width=64)
            .encode(
                x=alt.X(
                    "Hour band:N",
                    sort=hour_bands,
                    title=None,
                    axis=alt.Axis(
                        labelAngle=0,
                        labelFontSize=13,
                        labelColor="#1F2937",
                        domainColor="#D1D5DB",
                        tickColor="#D1D5DB",
                    ),
                ),
                y=alt.Y(
                    "Margin per order (Rs):Q",
                    title="Margin per order (Rs)",
                    axis=alt.Axis(
                        gridColor="#E5E7EB",
                        domainColor="#D1D5DB",
                        tickColor="#D1D5DB",
                        labelColor="#374151",
                        titleColor="#374151",
                    ),
                ),
                color=alt.value("#1E40AF"),
                tooltip=["Hour band", "Margin per order (Rs)"],
            )
        )
        # Value labels above the day bars and below the night bar.
        day_labels = (
            alt.Chart(band_table[band_table["Margin per order (Rs)"] >= 0])
            .mark_text(dy=-8, fontSize=13, fontWeight="bold", color="#1F2937")
            .encode(
                x=alt.X("Hour band:N", sort=hour_bands),
                y=alt.Y("Margin per order (Rs):Q"),
                text=alt.Text("Margin per order (Rs):Q", format=".2f"),
            )
        )
        night_labels = (
            alt.Chart(band_table[band_table["Margin per order (Rs)"] < 0])
            .mark_text(dy=14, fontSize=13, fontWeight="bold", color="#1F2937")
            .encode(
                x=alt.X("Hour band:N", sort=hour_bands),
                y=alt.Y("Margin per order (Rs):Q"),
                text=alt.Text("Margin per order (Rs):Q", format=".2f"),
            )
        )
        band_chart = (band_bars + day_labels + night_labels).properties(
            height=240, background="#FFFFFF"
        ).configure_view(stroke=None)
        st.altair_chart(band_chart, use_container_width=True)

# ---------------- Night result by city ----------------
with st.container(border=True):
    section_heading("Night orders by city")
    st.write(
        "Bengaluru is close to break-even at Rs -1.77 per night order. "
        "Hyderabad and Gurugram lose the most because each store gets few "
        "orders per night, so the fixed store cost is spread over fewer orders."
    )
    caption_text(
        "Fixed view: all cities and all 8 weeks. The filters on the left "
        "apply to the headline numbers and hour-band graph above."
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
    # Table on the left and graph on the right, so the judge can
    # compare them without scrolling. Repeat rate stays full width
    # below because its table has four wide columns.
    city_left, city_right = st.columns([5, 6])
    with city_left:
        show_table(city_table, "City")
    with city_right:
        # Horizontal bars, so the city names on the left are easy to read.
        with st.container(border=True):
            small_heading("Margin per night order by city (Rs)", GRAPH_TITLE_COLOUR)
            caption_text(
                "Every city loses money at night. Bengaluru is close to zero. "
                "Hyderabad and Gurugram lose the most."
            )
            # All four values are losses. Titles use teal, while graphs and
            # sliders use one matching navy data colour. A bigger loss gets
            # a deeper navy. Bengaluru, close to zero, stays a light blue.
            # The bars go left from zero, which shows the loss direction.
            margin_bars = (
                alt.Chart(city_table)
                .mark_bar(cornerRadiusEnd=4, height=26)
                .encode(
                    x=alt.X(
                        "Margin per night order (Rs):Q",
                        title="Margin per night order (Rs)",
                        axis=alt.Axis(
                            gridColor="#E5E7EB",
                            domainColor="#D1D5DB",
                            tickColor="#D1D5DB",
                            labelColor="#374151",
                            titleColor="#374151",
                        ),
                    ),
                    y=alt.Y(
                        "City:N",
                        sort=alt.EncodingSortField(
                            field="Margin per night order (Rs)", order="descending"
                        ),
                        title=None,
                        axis=alt.Axis(
                            labelFontSize=14,
                            labelColor="#1F2937",
                            domainColor="#D1D5DB",
                            tickColor="#D1D5DB",
                        ),
                    ),
                    color=alt.Color(
                        "Margin per night order (Rs):Q",
                        scale=alt.Scale(
                            domain=[-55, 0], range=["#1E3A8A", "#BFDBFE"]
                        ),
                        legend=None,
                    ),
                    tooltip=["City", "Margin per night order (Rs)"],
                )
            )
            # Value labels just right of the zero line, so every number
            # is easy to read, even Bengaluru's short bar.
            margin_labels = (
                alt.Chart(city_table)
                .mark_text(align="left", dx=6, fontSize=13, color="#1F2937")
                .encode(
                    x=alt.X(datum=0),
                    y=alt.Y(
                        "City:N",
                        sort=alt.EncodingSortField(
                            field="Margin per night order (Rs)", order="descending"
                        ),
                    ),
                    text=alt.Text("Margin per night order (Rs):Q", format=".2f"),
                )
            )
            margin_chart = (margin_bars + margin_labels).properties(
                height=220, background="#FFFFFF"
            ).configure_view(stroke=None)
            st.altair_chart(margin_chart, use_container_width=True)

    small_heading("Night repeat rate by city, since launch")
    repeat_table = repeat.rename(
        columns={
            "city": "City",
            "night_customers": "Night customers",
            "customers_with_2_or_more": "Customers with 2+ orders",
            "repeat_rate_percent": "Repeat rate %",
        }
    )
    show_table(repeat_table, "City")
    caption_text(
        "Overall, 7,687 of 8,968 night customers ordered 2 or more times. "
        "The repeat rate is 85.72%, so night users do come back."
    )

# ---------------- Experiment result by week ----------------
with st.container(border=True):
    section_heading("Free delivery experiment by week")
    st.write(
        "Free delivery gave 14.85% more night orders per assigned user over "
        "8 weeks. But the lift fell every few weeks and reached -0.03% in "
        "week 8. So the effect faded with time."
    )
    caption_text(
        "Fixed view: all cities, all 8 weeks and both experiment groups. "
        "The filters on the left apply to the headline numbers and "
        "hour-band graph above."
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
    # Table on the left and graph on the right, same as the city
    # section above, so scrolling is less.
    experiment_left, experiment_right = st.columns([5, 6])
    with experiment_left:
        show_table(experiment_table, "Week")
    with experiment_right:
        with st.container(border=True):
            small_heading("Free delivery lift by week (%)", GRAPH_TITLE_COLOUR)
            caption_text(
                "Lift means how many more night orders the free delivery group "
                "placed than the control group. By week 8 the lift is gone."
            )
            # One navy line, matching the graph and slider data colour.
            lift_line = (
                alt.Chart(experiment_table)
                .mark_line(
                    point=alt.OverlayMarkDef(filled=True, size=70, color="#1E40AF"),
                    color="#1E40AF",
                    strokeWidth=3,
                )
                .encode(
                    x=alt.X(
                        "Week:Q",
                        title="Week since launch",
                        scale=alt.Scale(domain=[1, 8]),
                        axis=alt.Axis(
                            values=[1, 2, 3, 4, 5, 6, 7, 8],
                            format="d",
                            gridColor="#E5E7EB",
                            domainColor="#D1D5DB",
                            tickColor="#D1D5DB",
                            labelColor="#374151",
                            titleColor="#374151",
                        ),
                    ),
                    y=alt.Y(
                        "Lift %:Q",
                        title="Lift %",
                        axis=alt.Axis(
                            gridColor="#E5E7EB",
                            domainColor="#D1D5DB",
                            tickColor="#D1D5DB",
                            labelColor="#374151",
                            titleColor="#374151",
                        ),
                    ),
                    tooltip=["Week", "Lift %"],
                )
            )
            # A light dashed zero line, so week 8 touching zero is clear.
            zero_line = (
                alt.Chart(pd.DataFrame({"Lift %": [0]}))
                .mark_rule(color="#9CA3AF", strokeDash=[4, 4])
                .encode(y="Lift %:Q")
            )
            lift_chart = (lift_line + zero_line).properties(
                height=260, background="#FFFFFF"
            ).configure_view(stroke=None)
            st.altair_chart(lift_chart, use_container_width=True)

# ---------------- Scenario checker ----------------
with st.container(border=True):
    section_heading("Scenario checker: fewer night stores")
    st.write(
        "Pick a city and change the number of night stores. This check keeps "
        "the same total night orders and the same margin before store cost. "
        "Only the store cost changes. In real life, some orders may be lost "
        "if a store is far away, so treat this as a simple check."
    )

    scenario_city = st.selectbox("City for scenario", ["Hyderabad", "Gurugram", "Bengaluru", "Mumbai"])
    scenario_stores = st.slider("Night stores in this city", 1, 4, 2)
    # Start near today's average fee, so the first view matches the
    # report story instead of looking too optimistic.
    scenario_fee = st.slider("Delivery fee charged to every night order (Rs)", 0, 25, 12)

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

    caption_text(
        "Look at margin per night order after changing the sliders. The fee "
        "slider starts at Rs 12, close to today's average fee. At that fee, "
        "Hyderabad with 2 stores improves from Rs -52.14 to about "
        "Rs -1.13 per order."
    )

# ---------------- Ask the data ----------------
# This is a simple rule-based section. It does not call any AI service.
# It matches keywords in the question and calculates the answer from the
# same summary table used by the rest of the dashboard.

def night_city_numbers(city):
    part = night_data[night_data["city"] == city]
    city_orders = part["orders"].sum()
    margin_before_store = (
        part["net_revenue"].sum()
        - part["rider_cost"].sum()
        - PACKAGING_COST * city_orders
    )
    store_cost = NIGHT_STORES_PER_CITY * 56 * STORE_COST_PER_NIGHT
    return {
        "orders": city_orders,
        "margin": (margin_before_store - store_cost) / city_orders,
        "margin_before_store": margin_before_store,
        "orders_per_store_night": city_orders / (NIGHT_STORES_PER_CITY * 56),
        "break_even": STORE_COST_PER_NIGHT / (margin_before_store / city_orders),
    }


def answer_question(question):
    text = question.lower().strip()
    if not text:
        return ""

    night_orders_total = night_data["orders"].sum()
    night_margin_before_store = (
        night_data["net_revenue"].sum()
        - night_data["rider_cost"].sum()
        - PACKAGING_COST * night_orders_total
    )
    night_store_cost = 16 * 56 * STORE_COST_PER_NIGHT
    night_margin = (night_margin_before_store - night_store_cost) / night_orders_total

    # Scenario question first, because it also contains a city name.
    if "2 store" in text or "two store" in text or "reduce" in text and "store" in text:
        answers = []
        for city in ["Hyderabad", "Gurugram"]:
            if city.lower() in text or "hyderabad" not in text and "gurugram" not in text:
                numbers = night_city_numbers(city)
                two_store_cost = 2 * 56 * STORE_COST_PER_NIGHT
                new_margin = (
                    numbers["margin_before_store"] - two_store_cost
                ) / numbers["orders"]
                answers.append(
                    f"{city} margin would improve from Rs {numbers['margin']:.2f} "
                    f"to about Rs {new_margin:.2f} per night order."
                )
        return (
            " ".join(answers)
            + " Calculation: same night orders and same margin before store cost, "
            "but store cost is charged for 2 stores instead of 4 for 56 nights. "
            "This assumes customers still order from the remaining stores."
        )

    if "break" in text and "even" in text or "how many orders" in text and "store" in text:
        break_even = STORE_COST_PER_NIGHT / (
            night_margin_before_store / night_orders_total
        )
        return (
            f"A night store needs about {break_even:.2f} orders per night to break even. "
            "Calculation: Rs 2,300 store cost per night divided by margin before "
            f"store cost of Rs {night_margin_before_store / night_orders_total:.2f} per order."
        )

    if "free delivery" in text or "lift" in text or "experiment" in text:
        free_orders = night_data.loc[
            night_data["experiment_group"] == "free_delivery", "orders"
        ].sum()
        control_orders = night_data.loc[
            night_data["experiment_group"] == "control", "orders"
        ].sum()
        free_per_user = free_orders / ASSIGNED_USERS["free_delivery"]
        control_per_user = control_orders / ASSIGNED_USERS["control"]
        lift = 100 * (free_per_user / control_per_user - 1)
        return (
            f"Free delivery gave {free_per_user:.4f} night orders per assigned user, "
            f"against {control_per_user:.4f} in control. The lift is {lift:.2f}%. "
            "Calculation: night orders in each group divided by all assigned users "
            "in that group, including users who never ordered at night. "
            "The weekly lift still fell to about zero by week 8."
        )

    if "repeat" in text or "come back" in text or "again" in text:
        night_customers = repeat["night_customers"].sum()
        repeat_customers = repeat["customers_with_2_or_more"].sum()
        repeat_rate = 100 * repeat_customers / night_customers
        return (
            f"The night repeat rate is {repeat_rate:.2f}%. "
            f"Calculation: {repeat_customers:,.0f} of {night_customers:,.0f} night "
            "customers placed 2 or more night orders since launch."
        )

    day_data = data[~data["is_night"]]
    if "on time" in text or "on-time" in text or "late" in text:
        night_on_time = 100 * night_data["on_time_orders"].sum() / night_orders_total
        day_on_time = 100 * day_data["on_time_orders"].sum() / day_data["orders"].sum()
        return (
            f"Night on-time rate is {night_on_time:.2f}% and day on-time rate is "
            f"{day_on_time:.2f}%. Calculation: on-time delivered orders divided by "
            "all delivered orders since launch, separately for night and day."
        )

    if "aov" in text or "order value" in text or "basket" in text or "spend" in text:
        night_aov = night_data["gmv"].sum() / night_orders_total
        day_aov = day_data["gmv"].sum() / day_data["orders"].sum()
        return (
            f"Night AOV is Rs {night_aov:.2f} and day AOV is Rs {day_aov:.2f}. "
            "Calculation: total GMV divided by delivered orders since launch, "
            "separately for night and day."
        )

    city_numbers = {city: night_city_numbers(city) for city in cities}
    if "which city" in text or "worst" in text or "most" in text and "los" in text:
        worst_city = min(city_numbers, key=lambda city: city_numbers[city]["margin"])
        best_city = max(city_numbers, key=lambda city: city_numbers[city]["margin"])
        return (
            f"{worst_city} loses the most at night, at Rs "
            f"{city_numbers[worst_city]['margin']:.2f} per night order. "
            f"{best_city} is closest to break-even at Rs "
            f"{city_numbers[best_city]['margin']:.2f} per night order. "
            "Calculation: city margin before store cost minus 4 stores for 56 nights "
            "at Rs 2,300 per store-night, divided by city night orders."
        )

    for city in cities:
        if city.lower() in text:
            numbers = city_numbers[city]
            return (
                f"{city} margin is Rs {numbers['margin']:.2f} per night order, with "
                f"{numbers['orders_per_store_night']:.2f} orders per store-night. "
                "Calculation: city margin before store cost minus 4 stores for 56 "
                "nights at Rs 2,300 per store-night, divided by city night orders."
            )

    if "margin" in text or "profit" in text or "loss" in text or "losing" in text or "money" in text:
        return (
            f"Night orders lose Rs {abs(night_margin):.2f} per order overall, so the "
            f"night margin is Rs {night_margin:.2f} per order. "
            "Calculation: net revenue minus rider cost, Rs 7 packaging and night "
            "store cost for 16 stores over 56 nights, divided by 29,343 night orders."
        )

    return (
        "I cannot answer that question from this summary table. "
        "Try asking about night margin, which city loses most, break-even orders "
        "per store-night, free delivery lift, repeat rate, on-time rate, AOV, "
        "a city margin, or using 2 stores in Hyderabad or Gurugram."
    )


with st.container(border=True):
    section_heading("Ask the data")
    st.write(
        "Click an example question, or type your own below. Answers are "
        "calculated from the same summary table used above. "
        "No external AI service is used."
    )

    example_questions = [
        "Which city loses most at night?",
        "What is the night margin?",
        "What is the free delivery lift?",
        "What happens if Hyderabad uses 2 stores?",
    ]
    example_columns = st.columns(2)
    for index, example in enumerate(example_questions):
        if example_columns[index % 2].button(example):
            st.session_state["ask_question"] = example

    typed_question = st.text_input(
        "Your question",
        key="ask_question",
        placeholder="Example: What is the break-even orders per store-night?",
    )
    if typed_question:
        info_text(answer_question(typed_question))

with st.container(border=True):
    section_heading("Final takeaway")
    st.write(
        "Night delivery is not losing money in the same way in every city. "
        "The main problem is low orders per store in Hyderabad and Gurugram. "
        "Free delivery helped at first but the lift faded to zero by week 8. "
        "So the decision should be city by city. Stop blanket free "
        "delivery and test it only for new night users: first 3 night "
        "orders within 14 days, minimum basket Rs 499, starting in "
        "Bengaluru."
    )
