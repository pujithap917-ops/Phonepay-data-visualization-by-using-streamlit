import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="PhonePe Pulse Dashboard",
    page_icon="📱",
    layout="wide"
)

# =====================================================
# 2. CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>
.stApp {
    background-color: #f7f4fc;
}
h1, h2, h3 {
    color: #5f259f !important;
}
p, label, .stMarkdown {
    color: #333333;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e1d4f1;
    box-shadow: 1px 2px 5px #e8e0f0;
}
[data-testid="stSidebar"] {
    background-color: #eee5fa;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. TITLE
# =====================================================

st.title("📱 PhonePe Pulse Data Visualization Dashboard")

st.subheader(
    "Digital Payments | Transaction Analytics | User Insights"
)

st.markdown("---")

# =====================================================
# 4. AUTOMATIC DATASET SEARCH
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

def find_csv_files():
    folders = [
        BASE_DIR / "data" / "cleaned",
        BASE_DIR / "data",
        BASE_DIR
    ]

    found = {}

    for folder in folders:
        if folder.exists():
            for file in folder.rglob("*.csv"):
                found[str(file)] = file

    return list(found.values())

csv_files = find_csv_files()

st.sidebar.header("📂 Dataset Management")

def find_matching_file(keyword):
    matches = [
        file for file in csv_files
        if keyword in file.stem.lower()
    ]
    return matches[0] if matches else None

def read_csv_safely(file):
    try:
        if hasattr(file, "read"):
            file.seek(0)
            return pd.read_csv(file)
        return pd.read_csv(file)
    except Exception as error:
        st.error(f"Unable to read CSV: {error}")
        return pd.DataFrame()

def load_dataset(keyword, label):
    matching_file = find_matching_file(keyword)

    if matching_file:
        st.sidebar.success(
            f"{label}: {matching_file.name}"
        )
        return read_csv_safely(matching_file)

    st.sidebar.warning(f"{label} not found.")

    uploaded = st.sidebar.file_uploader(
        f"Upload {label} CSV",
        type=["csv"],
        key=f"upload_{keyword}"
    )

    if uploaded is not None:
        return read_csv_safely(uploaded)

    return pd.DataFrame()

transactions = load_dataset("transaction", "Transaction Dataset")
users = load_dataset("user", "User Dataset")
map_transactions = load_dataset("map_transaction", "Map Transaction Dataset")
map_users = load_dataset("map_user", "Map User Dataset")

# =====================================================
# 5. COLUMN NAME STANDARDIZATION
# =====================================================


def standardize_columns(df):
    df = df.copy()

    # Standardize column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )

    # Rename actual PhonePe dataset columns
    aliases = {
        "state": ["states", "state_name"],
        "year": ["transaction_year"],
        "quarter": ["transaction_quarter"],
        "transaction_type": [
            "trans_type", "transactiontype", "type"
        ],
        "transaction_count": [
            "trans_counts",
            "transactions_count",
            "count",
            "total_transactions"
        ],
        "transaction_amount": [
            "transactions_amount",
            "amount",
            "total_amount"
        ],
        "registered_users": [
            "registeredusers",
            "total_registered_users"
        ],
        "app_opens": [
            "appopens",
            "total_app_opens"
        ],
        "brand": ["mobile_brand", "device_brand"],
        "district": ["district_name"]
    }

    # Rename columns
    for standard, alternatives in aliases.items():
        if standard not in df.columns:
            for alternative in alternatives:
                if alternative in df.columns:
                    df.rename(
                        columns={alternative: standard},
                        inplace=True
                    )
                    break

    # Remove unnecessary index columns
    df = df.loc[
        :,
        ~df.columns.str.startswith("unnamed")
    ]

    return df

transactions = standardize_columns(transactions)
users = standardize_columns(users)
map_transactions = standardize_columns(map_transactions)
map_users = standardize_columns(map_users)

# =====================================================
# 6. CHECK TRANSACTION DATA
# =====================================================

required = [
    "state",
    "year",
    "quarter",
    "transaction_type",
    "transaction_count",
    "transaction_amount"
]

if transactions.empty:

    st.warning(
        "Please upload your PhonePe transaction CSV "
        "using the sidebar."
    )

    st.info("""
    Expected transaction columns:

    state, year, quarter, transaction_type,
    transaction_count, transaction_amount

    Place your CSV in data/cleaned/ or upload it
    using the sidebar.
    """)

    st.stop()

missing = [
    col for col in required
    if col not in transactions.columns
]

if missing:

    st.error(f"Required columns missing: {missing}")

    st.write("Available columns:")
    st.write(transactions.columns.tolist())

    st.info(
        "Please check your CSV columns or share "
        "a screenshot so the code can be adjusted."
    )

    st.stop()

# =====================================================
# 7. DATA CLEANING
# =====================================================

transactions["state"] = (
    transactions["state"]
    .astype(str)
    .str.replace("_", " ", regex=False)
    .str.title()
)

for col in [
    "year", "quarter",
    "transaction_count", "transaction_amount"
]:
    transactions[col] = pd.to_numeric(
        transactions[col], errors="coerce"
    )

transactions = transactions.dropna(
    subset=[
        "year", "quarter",
        "transaction_count", "transaction_amount"
    ]
)

if transactions.empty:
    st.error("No valid transaction records found.")
    st.stop()

transactions["year"] = transactions["year"].astype(int)
transactions["quarter"] = transactions["quarter"].astype(int)

# =====================================================
# 8. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("---")
st.sidebar.header("🔎 Dashboard Filters")

def add_filter(df, column, label):
    values = sorted(df[column].dropna().unique().tolist())

    return st.sidebar.multiselect(
        label,
        values,
        default=values,
        key=f"filter_{column}"
    )

selected_years = add_filter(
    transactions, "year", "1. Select Year"
)

selected_quarters = add_filter(
    transactions, "quarter", "2. Select Quarter"
)

selected_states = add_filter(
    transactions, "state", "3. Select State"
)

selected_types = add_filter(
    transactions, "transaction_type", "4. Transaction Type"
)

# Optional additional filters
if "district" in transactions.columns:
    selected_districts = add_filter(
        transactions, "district", "5. District"
    )
else:
    selected_districts = []

if "brand" in transactions.columns:
    selected_brands = add_filter(
        transactions, "brand", "6. Brand"
    )
else:
    selected_brands = []

# =====================================================
# 9. APPLY FILTERS
# =====================================================

df = transactions[
    transactions["year"].isin(selected_years) &
    transactions["quarter"].isin(selected_quarters) &
    transactions["state"].isin(selected_states) &
    transactions["transaction_type"].isin(selected_types)
].copy()

if "district" in df.columns and selected_districts:
    df = df[df["district"].isin(selected_districts)]

if "brand" in df.columns and selected_brands:
    df = df[df["brand"].isin(selected_brands)]

# =====================================================
# 10. KPI CARDS
# =====================================================

st.header("📊 Key Performance Indicators")

total_transactions = df["transaction_count"].sum()
total_amount = df["transaction_amount"].sum()

average_value = (
    total_amount / total_transactions
    if total_transactions > 0 else 0
)

total_states = df["state"].nunique()

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Total Transactions",
    f"{total_transactions:,.0f}"
)

k2.metric(
    "Transaction Amount",
    f"₹{total_amount / 10000000:,.2f} Cr"
)

k3.metric(
    "Average Transaction Value",
    f"₹{average_value:,.2f}"
)

k4.metric(
    "States Covered",
    f"{total_states}"
)

st.markdown("---")

if df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# =====================================================
# 11. STATE-WISE TRANSACTION ANALYSIS
# =====================================================

st.header("📍 State-wise Transaction Analysis")

state_data = (
    df.groupby("state", as_index=False)
    .agg(
        transaction_count=("transaction_count", "sum"),
        transaction_amount=("transaction_amount", "sum")
    )
    .sort_values("transaction_amount", ascending=False)
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        state_data.head(10),
        x="state",
        y="transaction_amount",
        title="Top 10 States by Transaction Amount",
        color="transaction_amount",
        color_continuous_scale="Purples"
    )

    fig.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        state_data.head(10),
        x="state",
        y="transaction_count",
        title="Top 10 States by Transaction Count",
        color="transaction_count",
        color_continuous_scale="Purples"
    )

    fig.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(fig, use_container_width=True)

# =====================================================
# 12. TRANSACTION CATEGORY ANALYSIS
# =====================================================

st.header("💳 Transaction Category Analysis")

type_data = (
    df.groupby("transaction_type", as_index=False)
    ["transaction_count"].sum()
)

col1, col2 = st.columns(2)

with col1:

    fig = px.pie(
        type_data,
        names="transaction_type",
        values="transaction_count",
        title="Transaction Distribution by Type",
        hole=0.4,
        color_discrete_sequence=px.colors.sequential.Purples
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        type_data,
        x="transaction_type",
        y="transaction_count",
        title="Transaction Count by Category",
        color="transaction_count",
        color_continuous_scale="Purples"
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================================
# 13. YEAR-WISE ANALYSIS
# =====================================================

st.header("📅 Year-wise Transaction Trends")

year_data = (
    df.groupby("year", as_index=False)
    .agg(
        transaction_count=("transaction_count", "sum"),
        transaction_amount=("transaction_amount", "sum")
    )
)

fig = px.line(
    year_data,
    x="year",
    y="transaction_count",
    markers=True,
    title="Year-wise Transaction Growth"
)

st.plotly_chart(fig, use_container_width=True)

year_data["growth_percentage"] = (
    year_data["transaction_count"].pct_change() * 100
)

st.subheader("Year-over-Year Growth")

st.dataframe(
    year_data,
    use_container_width=True,
    hide_index=True
)

# =====================================================
# 14. QUARTER-WISE ANALYSIS
# =====================================================

st.header("📆 Quarter-wise Transaction Analysis")

quarter_data = (
    df.groupby("quarter", as_index=False)
    ["transaction_amount"].sum()
)

fig = px.bar(
    quarter_data,
    x="quarter",
    y="transaction_amount",
    title="Quarter-wise Transaction Amount",
    color="transaction_amount",
    color_continuous_scale="Purples"
)

st.plotly_chart(fig, use_container_width=True)

# =====================================================
# 15. USER ANALYSIS
# =====================================================

st.header("👥 User Analysis")

if not users.empty:

    user_required = ["registered_users", "app_opens"]

    available = [
        col for col in user_required
        if col in users.columns
    ]

    if available:

        user_cols = st.columns(len(available))

        for i, col in enumerate(available):

            value = pd.to_numeric(
                users[col], errors="coerce"
            ).sum()

            user_cols[i].metric(
                col.replace("_", " ").title(),
                f"{value:,.0f}"
            )

    if {"brand", "count"}.issubset(users.columns):

        brand_data = (
            users.groupby("brand", as_index=False)
            ["count"].sum()
            .sort_values("count", ascending=False)
        )

        fig = px.bar(
            brand_data.head(10),
            x="brand",
            y="count",
            title="Mobile Brand-wise User Analysis",
            color="count",
            color_continuous_scale="Purples"
        )

        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Upload your User Dataset to enable user analysis.")

# =====================================================
# 16. DISTRICT ANALYSIS
# =====================================================

st.header("🏙️ District-wise Analysis")

if not map_transactions.empty:

    if "district" in map_transactions.columns:

        district_metric = (
            "transaction_amount"
            if "transaction_amount" in map_transactions.columns
            else "amount" if "amount" in map_transactions.columns
            else None
        )

        if district_metric:

            district_data = (
                map_transactions.groupby(
                    "district", as_index=False
                )[district_metric].sum()
                .sort_values(district_metric, ascending=False)
                .head(10)
            )

            fig = px.bar(
                district_data,
                x="district",
                y=district_metric,
                title="Top 10 Districts",
                color=district_metric,
                color_continuous_scale="Purples"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("District amount column not found.")

    else:
        st.info("District column not found in map dataset.")

else:
    st.info("Upload Map Transaction CSV to enable district analysis.")

# =====================================================
# 17. TOP TRANSACTION ANALYSIS
# =====================================================

st.header("🏆 Top Transaction Records")

top_data = load_csv = None

if not map_transactions.empty:
    st.write("Map transaction records:")
    st.dataframe(
        map_transactions.head(10),
        use_container_width=True,
        hide_index=True
    )

# =====================================================
# 18. BUSINESS RECOMMENDATIONS
# =====================================================

st.header("💡 Business Recommendations")

best_state = state_data.iloc[0]["state"]

best_type = (
    type_data.sort_values(
        "transaction_count", ascending=False
    ).iloc[0]["transaction_type"]
)

st.markdown(f"""
1. **Top-performing state:** {best_state} has the highest
   transaction amount in the selected data.

2. **Popular payment category:** {best_type} has the highest
   transaction volume.

3. **Market expansion:** Identify states with lower transaction
   values and study opportunities for digital payment adoption.

4. **Customer engagement:** Improve user experience and encourage
   more digital payment activity.

5. **Growth monitoring:** Track yearly and quarterly trends to
   support business decisions.
""")

# =====================================================
# 19. DOWNLOAD FILTERED DATA
# =====================================================

st.markdown("---")
st.header("📥 Download Report")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Transaction CSV",
    data=csv,
    file_name="PhonePe_Transaction_Report.csv",
    mime="text/csv"
)

# =====================================================
# 20. PROJECT OVERVIEW
# =====================================================

st.markdown("---")

st.header("📌 Project Overview")

st.write("""
**Project Name:** PhonePe Pulse Data Visualization and Exploration

**Domain:** Fintech

**Technologies:** Python, Pandas, Streamlit, Plotly

**Objective:** Analyze PhonePe digital payment transactions,
user engagement and regional trends.

**Outcome:** An interactive dashboard for understanding
payment patterns, transaction growth and regional performance.
""")

st.success("PhonePe Pulse Dashboard Loaded Successfully!")
