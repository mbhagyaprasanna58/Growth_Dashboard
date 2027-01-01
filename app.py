
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------
# 1. Page Configuration
# --------------------------------

st.set_page_config(
    page_title="Growth5000 Analytics",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# 2. Load Cleaned Dataset
# --------------------------------

@st.cache_data
def load_data():
    return pd.read_csv(
        "loaded_data/company_growth_cleaned.csv"
    )

data = load_data()

# --------------------------------
# 3. Dashboard Title
# --------------------------------

st.title("📊 Growth5000 | Business Intelligence Dashboard")

st.markdown("### US Fast-Growing Companies — 2014")
st.markdown("---")

# --------------------------------
# 4. Sidebar Filters
# --------------------------------

st.sidebar.header("Dashboard Filters")

selected_industry = st.sidebar.multiselect(
    "Select Industry",
    options=sorted(data["industry"].dropna().unique()),
    default=sorted(data["industry"].dropna().unique())
)

selected_state = st.sidebar.multiselect(
    "Select State",
    options=sorted(data["state_l"].dropna().unique()),
    default=sorted(data["state_l"].dropna().unique())
)

# --------------------------------
# 5. Filter Data
# --------------------------------

filtered_data = data[
    (data["industry"].isin(selected_industry)) &
    (data["state_l"].isin(selected_state))
]

if filtered_data.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# --------------------------------
# 6. KPI Calculations
# --------------------------------

total_companies = filtered_data["company"].nunique()

total_revenue = filtered_data["revenue"].sum()

total_employees = filtered_data["workers"].sum()

average_growth = filtered_data["growth"].mean()

average_revenue = filtered_data["revenue"].mean()

total_industries = filtered_data["industry"].nunique()


# --------------------------------
# 7. KPI Cards
# --------------------------------

st.subheader("Business Performance Overview")

# First row
c1, c2, c3 = st.columns(3)

c1.metric("Total Companies", f"{total_companies:,}")
c2.metric("Total Revenue", f"${total_revenue/1e9:.2f}B")
c3.metric("Total Employees", f"{total_employees:,}")

# Second row
c4, c5, c6 = st.columns(3)

c4.metric("Average Growth", f"{average_growth:.2f}%")
c5.metric("Average Revenue", f"${average_revenue:,.2f}")
c6.metric("Total Industries", f"{total_industries:,}")

st.markdown("---")


# --------------------------------
# 8. Top 10 Fastest Growing Companies
# --------------------------------

st.subheader("Company Performance Analysis")

col1, col2 = st.columns(2)

with col1:

    st.markdown("#### Top 10 Fastest Growing Companies")

    top_growth = (
        filtered_data.nlargest(10, "growth")
        .sort_values("growth")
    )

    fig, ax = plt.subplots(figsize=(8, 6))

    ax.barh(
        top_growth["company"],
        top_growth["growth"]
    )

    ax.set_xlabel("Growth (%)")
    ax.set_ylabel("Company")
    ax.set_title("Top 10 Companies by Growth")

    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


# --------------------------------
# 9. Top 10 Companies by Revenue
# --------------------------------

with col2:

    st.markdown("#### Top 10 Companies by Revenue")

    top_revenue = (
        filtered_data.nlargest(10, "revenue")
        .sort_values("revenue")
    )

    fig, ax = plt.subplots(figsize=(8, 6))

    ax.barh(
        top_revenue["company"],
        top_revenue["revenue"] / 1e9
    )

    ax.set_xlabel("Revenue ($ Billion)")
    ax.set_ylabel("Company")
    ax.set_title("Top 10 Companies by Revenue")

    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


st.markdown("---")


# --------------------------------
# 10. Industry Growth Analysis
# --------------------------------

st.subheader("Industry & Revenue Analysis")

col3, col4 = st.columns(2)

with col3:

    st.markdown("#### Average Growth by Industry")

    industry_growth = (
        filtered_data.groupby("industry")["growth"]
        .mean()
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(8, 7))

    ax.barh(
        industry_growth.index,
        industry_growth.values
    )

    ax.set_xlabel("Average Growth (%)")
    ax.set_ylabel("Industry")
    ax.set_title("Average Growth by Industry")

    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


# --------------------------------
# 11. Company Growth vs Revenue
# --------------------------------

with col4:

    st.markdown("#### Company Growth vs Revenue")

    fig, ax = plt.subplots(figsize=(8, 7))

    ax.scatter(
        filtered_data["growth"],
        filtered_data["revenue"] / 1e9,
        alpha=0.6
    )

    ax.set_xlabel("Growth (%)")
    ax.set_ylabel("Revenue ($ Billion)")
    ax.set_title("Growth vs Revenue")

    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


st.markdown("---")



# --------------------------------
# 12. Company Distribution Analysis
# --------------------------------

st.subheader("Company Distribution Analysis")

col5, col6 = st.columns(2)

# --------------------------------
# A. Company Distribution by Industry
# --------------------------------

with col5:

    st.markdown("#### Company Distribution by Industry")

    # Count companies in each industry
    industry_count = filtered_data["industry"].value_counts()

    # Select Top 10 industries
    top_10 = industry_count.head(10).copy()

    # Combine remaining industries
    others = industry_count.iloc[10:].sum()

    if others > 0:
        top_10.loc["Others"] = others

    # Create pie chart
    fig, ax = plt.subplots(figsize=(8, 7))

    ax.pie(
        top_10,
        labels=top_10.index,
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.8
    )

    ax.set_title("Company Distribution by Industry")

    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


# --------------------------------
# B. Industry-wise Company Summary
# --------------------------------

with col6:

    st.markdown("#### Industry-wise Company Count")

    industry_summary = (
        filtered_data.groupby("industry")
        .agg(
            Total_Companies=("company", "nunique"),
            Average_Growth=("growth", "mean"),
            Total_Revenue=("revenue", "sum")
        )
        .sort_values(
            "Total_Companies",
            ascending=False
        )
        .reset_index()
    )

    # Format numerical columns
    industry_summary["Average_Growth"] = (
        industry_summary["Average_Growth"].round(2)
    )

    industry_summary["Total_Revenue"] = (
        industry_summary["Total_Revenue"].round(2)
    )

    st.dataframe(
        industry_summary,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------
# 13. Complete Company Dataset
# --------------------------------

st.markdown("---")

st.subheader("Complete Company Dataset")

# --------------------------------
# A. Search Companies
# --------------------------------

search_text = st.text_input(
    "🔍 Search Company",
    placeholder="Search by company, industry, state or city..."
)

# --------------------------------
# B. Search Filtering
# --------------------------------

if search_text:

    search_data = filtered_data[
        filtered_data.astype(str)
        .apply(
            lambda row: row.str.contains(
                search_text,
                case=False,
                na=False
            ).any(),
            axis=1
        )
    ]

else:

    search_data = filtered_data.copy()


# --------------------------------
# C. Display Record Count
# --------------------------------

st.write(
    f"Showing {len(search_data):,} records out of "
    f"{len(filtered_data):,} filtered records"
)


# --------------------------------
# D. Format Display Data
# --------------------------------

display_data = search_data.copy()

display_data["growth"] = display_data["growth"].round(2)

display_data["revenue"] = display_data["revenue"].round(2)


# --------------------------------
# E. Display Dataset
# --------------------------------

if not search_data.empty:

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

else:

    st.warning("No matching companies found.")


# --------------------------------
# F. Download Filtered Dataset
# --------------------------------

csv_data = search_data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Dataset (CSV)",
    data=csv_data,
    file_name="Growth5000_Filtered_Data.csv",
    mime="text/csv"
)


# --------------------------------
# G. Footer
# --------------------------------

st.markdown("---")

st.caption(
    "Growth5000 | Business Intelligence Dashboard | 2014"
)
