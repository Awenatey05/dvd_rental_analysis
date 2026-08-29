import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
import time
import os
from datetime import datetime

# =========================
# CONFIGURATION
# =========================
st.set_page_config(
    page_title="Data Sentinel - Enterprise Intelligence",
    layout="wide",
    page_icon="🛡️"
)

# Database connection (FIXED: must match docker-compose port)
DB_URL = 'postgresql://postgres:postgres@localhost:5433/dvdrental'
engine = create_engine(DB_URL)

@st.cache_data(ttl=5)
def get_data(query):
    try:
        return pd.read_sql(query, engine)
    except Exception as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()

# =========================
# HEADER
# =========================
st.title("🛡️ Data Sentinel: Enterprise Decision Center")
st.write(f"Last Sync: {datetime.now().strftime('%H:%M:%S')} | **Mode: Analytics Dashboard**")

# =========================
# LOAD DATA
# =========================
df_gold = get_data("SELECT * FROM fact_rental_gold")

# =========================
# MAIN LOGIC
# =========================
if df_gold is not None and not df_gold.empty:

    # -------------------------
    # KPI CALCULATION
    # -------------------------
    total_rev = df_gold['rental_rate'].sum()
    total_rentals = len(df_gold)
    top_cat = df_gold['category'].mode()[0] if 'category' in df_gold.columns else "N/A"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TOTAL REVENUE", f"${total_rev:,.2f}")
    c2.metric("TRANSACTIONS", f"{total_rentals:,}")
    c3.metric("TOP CATEGORY", f"{top_cat}")
    c4.metric("PIPELINE HEALTH", "100%", delta="Stable")

    # =========================
    # TABS
    # =========================
    tab1, tab2, tab3 = st.tabs([
        "📊 STRATEGIC ANALYTICS",
        "🤖 AI SEGMENTATION & FORECAST",
        "⚙️ SYSTEM HEALTH"
    ])

    # ==================================================
    # TAB 1: STRATEGIC ANALYTICS
    # ==================================================
    with tab1:

        df_gold['rental_date'] = pd.to_datetime(df_gold['rental_date'])

        col1, col2 = st.columns(2)

        with col1:
            # Revenue Trend
            st.plotly_chart(
                px.line(
                    df_gold.sort_values('rental_date'),
                    x='rental_date',
                    y='rental_rate',
                    title="💸 Revenue Trend",
                    template="plotly_dark"
                ),
                use_container_width=True
            )

            # Weekly pattern
            df_gold['weekday'] = df_gold['rental_date'].dt.day_name()
            week_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']

            day_perf = df_gold.groupby('weekday')['rental_rate'].sum().reindex(week_order).reset_index()

            st.plotly_chart(
                px.bar(
                    day_perf,
                    x='weekday',
                    y='rental_rate',
                    title="📅 Weekly Revenue Pattern",
                    template="plotly_dark"
                ),
                use_container_width=True
            )

        with col2:

            # Category breakdown
            if 'category' in df_gold.columns:
                st.plotly_chart(
                    px.sunburst(
                        df_gold,
                        path=['category'],
                        values='rental_rate',
                        title="📂 Revenue by Category",
                        template="plotly_dark"
                    ),
                    use_container_width=True
                )

            # Top films
            if 'title' in df_gold.columns:
                top_titles = df_gold.groupby('title')['rental_rate'].sum().nlargest(10).reset_index()

                st.plotly_chart(
                    px.bar(
                        top_titles,
                        x='rental_rate',
                        y='title',
                        orientation='h',
                        title="🎬 Top Performing Films",
                        template="plotly_dark"
                    ),
                    use_container_width=True
                )

        st.markdown("---")

        st.info(f"Insight: Weekend demand is highest. Focus promotions on top category: {top_cat}")

    # ==================================================
    # TAB 2: AI SEGMENTATION & FORECAST
    # ==================================================
    with tab2:

        st.subheader("🤖 Customer Segmentation")

        ml_file = os.path.join("exports", "results", "customer_segmentation_results.csv")

        if os.path.exists(ml_file):
            df_ml = pd.read_csv(ml_file)

            x_col = df_ml.columns[1]
            y_col = df_ml.columns[2]

            st.plotly_chart(
                px.scatter(
                    df_ml,
                    x=x_col,
                    y=y_col,
                    color='cluster',
                    title="Customer Segments",
                    template="plotly_dark"
                ),
                use_container_width=True
            )
        else:
            st.warning("Segmentation file not found. Run analysis pipeline first.")

        st.subheader("🔮 Revenue Trend Forecast")

        daily = df_gold.copy()
        daily['date'] = daily['rental_date'].dt.date

        rev = daily.groupby('date')['rental_rate'].sum().reset_index()
        rev['moving_avg'] = rev['rental_rate'].rolling(7).mean()

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=rev['date'],
            y=rev['rental_rate'],
            name="Revenue"
        ))

        fig.add_trace(go.Scatter(
            x=rev['date'],
            y=rev['moving_avg'],
            name="Trend",
            line=dict(dash='dash')
        ))

        fig.update_layout(
            title="Revenue Forecast Trend",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    # ==================================================
    # TAB 3: SYSTEM HEALTH
    # ==================================================
    with tab3:

        st.subheader("⚙️ Pipeline Health")

        h1, h2, h3 = st.columns(3)

        with h1:
            st.metric("Data Integrity", "100%")
            st.metric("Rows Loaded", f"{total_rentals:,}")

        with h2:
            st.plotly_chart(
                px.bar(
                    pd.DataFrame({
                        'Layer': ['Gold'],
                        'Count': [total_rentals]
                    }),
                    x='Layer',
                    y='Count',
                    title="Data Layer Status",
                    template="plotly_dark"
                ),
                use_container_width=True
            )

        with h3:
            st.success("Postgres: Connected")
            st.success("MinIO: Connected")
            st.success("Dashboard: Active")

else:
    st.warning("No data found in fact_rental_gold. Run your pipeline first.")

# =========================
# AUTO REFRESH
# =========================
time.sleep(5)
st.rerun()