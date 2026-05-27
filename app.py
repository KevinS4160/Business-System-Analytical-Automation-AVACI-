import streamlit as st
from pathlib import Path
import pandas as pd
import io
from src.pipeline import load_data, clean_data, compute_kpis
from src.analysis import compute_recommendations
from src.advanced_analytics import (
    forecast_sales,
    detect_anomalies,
    segment_customers,
    calculate_clv,
    identify_growth_opportunities,
)
from src.visualization import (
    plot_profit_by_product,
    plot_sales_by_region,
    plot_sales_trend,
    plot_units_by_product,
    plot_profit_margin_by_product,
    plot_sales_vs_cost_by_region,
    plot_heatmap_region_product,
    plot_cumulative_profit,
)
from src.export import export_to_excel, export_aggregated_report
from src.validation import validate_data
from src.logger import logger


st.set_page_config(
    page_title="AVACI Analytics Platform",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """<style>
    * { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; }
    .main { padding-top: 1rem; background-color: #0b1220; }
    .metric-card { background: linear-gradient(135deg, #ffffff 0%, #f5f7fa 100%); padding: 20px; border-radius: 8px; border: 1px solid #e5e7eb; box-shadow: 0 2px 6px rgba(2,6,23,0.4); }
    .stMetric { background-color: #ffffff !important; padding: 20px !important; border-radius: 8px !important; border: 1px solid #e5e7eb !important; box-shadow: 0 2px 6px rgba(2,6,23,0.06) !important; color: #0f1724 !important; }
    /* Force readable text color inside metric cards (override dark theme inheritance) */
    .metric-card, .stMetric, .metric-card *, .stMetric * { color: #0f1724 !important; background-color: #ffffff !important; opacity: 1 !important; }
    /* Streamlit metric-specific selectors */
    div[data-testid="stMetricValue"], div[data-testid="stMetricDeltaValue"], div[data-testid="stMetricLabel"] { color: #0f1724 !important; }
    h1 { color: #ffffff; font-weight: 700; letter-spacing: -0.5px; }
    h2 { color: #e6eef8; font-weight: 600; margin-top: 2rem; margin-bottom: 1rem; }
    h3 { color: #cbd5e1; font-weight: 500; }
    .stTabs [data-baseweb="tab-list"] { gap: 2px; border-bottom: 2px solid rgba(255,255,255,0.08); }
    .stTabs [data-baseweb="tab"] { border-radius: 6px 6px 0px 0px; border: 1px solid rgba(255,255,255,0.06); border-bottom: none; padding: 12px 20px; font-weight: 500; color: #e6eef8; background-color: transparent; }
    .stTabs [aria-selected="true"] { background-color: #071020; border-bottom: 2px solid #3b82f6; color: #ffffff; }
    .stButton>button { border-radius: 6px; border: 1px solid #d1d5db; padding: 10px 24px; font-weight: 500; transition: all 0.2s; }
    .stButton>button:hover { border-color: #3b82f6; color: #3b82f6; background-color: #f0f9ff; }
    .stInfo { background-color: #f0f9ff; border-left: 4px solid #3b82f6; }
    .stWarning { background-color: #fffbeb; border-left: 4px solid #f59e0b; }
    .stError { background-color: #fef2f2; border-left: 4px solid #ef4444; }
    .stSuccess { background-color: #f0fdf4; border-left: 4px solid #10b981; }
    /* Ensure container backgrounds are transparent so page background shows through */
    .stApp, .stApp .main, .block-container, .css-1lcbmhc { background-color: transparent !important; }
    </style>""",
    unsafe_allow_html=True,
)


def format_money(value: float) -> str:
    return f"${value:,.2f}"


def main() -> None:
    st.title("AVACI Analytics Platform")
    st.markdown(
        "<p style='color: #6b7280; font-size: 16px; margin-bottom: 2rem;'>Enterprise-grade analytics dashboard powered by advanced AI insights</p>",
        unsafe_allow_html=True
    )

    with st.sidebar:
        st.header("Configuration")
        data_source = st.radio("Data Source", ["Sample Data", "Upload CSV"])

        if data_source == "Upload CSV":
            uploaded_file = st.file_uploader("Upload sales CSV", type=["csv"])
            if uploaded_file:
                df = pd.read_csv(uploaded_file, parse_dates=["date"])
                st.success("✓ File uploaded successfully")
            else:
                st.info("Please upload a CSV file to proceed")
                return
        else:
            sample_path = Path("data/amazon_sales_1k.csv")
            if not sample_path.exists():
                sample_path = Path("data/sample_sales.csv")
            df = load_data(sample_path)
            st.info(f"Using sample data ({len(df):,} records)")

        st.markdown("---")
        st.subheader("Filters")
        regions = st.multiselect("Select Regions", df["region"].unique(), default=df["region"].unique())
        products = st.multiselect("Select Products", df["product"].unique(), default=df["product"].unique()[:10])
        
        date_range = st.date_input(
            "Date Range",
            value=(df["date"].min().date(), df["date"].max().date()),
            min_value=df["date"].min().date(),
            max_value=df["date"].max().date(),
        )

    # Apply filters
    df_filtered = df[
        (df["region"].isin(regions))
        & (df["product"].isin(products))
        & (df["date"].dt.date >= date_range[0])
        & (df["date"].dt.date <= date_range[1])
    ].copy()

    if len(df_filtered) == 0:
        st.error("No data matches the selected filters. Please adjust your selection.")
        return

    # Validate and clean
    is_valid, validation_issues = validate_data(df_filtered)
    if not is_valid:
        with st.expander("Data Quality Issues"):
            for issue in validation_issues:
                st.warning(issue)

    df_filtered = clean_data(df_filtered)
    kpis = compute_kpis(df_filtered)
    recommendations = compute_recommendations(df_filtered, kpis)
    growth_ops = identify_growth_opportunities(df_filtered, kpis)

    # Tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        ["Dashboard", "Analytics", "Insights", "Advanced", "Export", "Help"]
    )

    with tab1:
        st.subheader("Key Performance Indicators")
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric(
            "Total Sales",
            format_money(kpis["total_sales"]),
            delta=f"{(kpis['total_sales'] / len(df_filtered)):,.0f} per transaction",
        )
        col2.metric("Total Profit", format_money(kpis["total_profit"]), delta=f"{kpis['profit_margin']:.1f}% margin")
        col3.metric("Avg Order Value", format_money(kpis["avg_order_value"]))
        col4.metric("Total Records", str(kpis["records"]))
        col5.metric("Avg Profit/Tx", format_money(kpis["avg_profit_per_transaction"]))

        st.markdown("---")
        st.subheader("Top Insights")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Best Region:** {kpis['best_region']}")
            st.write(f"**Top Product:** {kpis['top_product']}")
        with col2:
            st.write(f"**Best Margin:** {kpis['best_margin_product']}")
            st.write(f"**Needs Attention:** {kpis['worst_margin_region']}")

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.pyplot(plot_sales_by_region(df_filtered))
        with col2:
            st.pyplot(plot_profit_by_product(df_filtered))

        col1, col2 = st.columns(2)
        with col1:
            st.pyplot(plot_sales_trend(df_filtered))
        with col2:
            st.pyplot(plot_cumulative_profit(df_filtered))

    with tab2:
        st.subheader("Comprehensive Visual Analysis")
        col1, col2 = st.columns(2)
        with col1:
            st.pyplot(plot_units_by_product(df_filtered))
        with col2:
            st.pyplot(plot_profit_margin_by_product(df_filtered))

        col1, col2 = st.columns(2)
        with col1:
            st.pyplot(plot_sales_vs_cost_by_region(df_filtered))
        with col2:
            st.pyplot(plot_heatmap_region_product(df_filtered))

    with tab3:
        st.subheader("Strategic Recommendations")
        st.markdown("### AI-Powered Business Recommendations")
        for i, rec in enumerate(recommendations, 1):
            st.info(f"**{i}.** {rec}")

        st.markdown("### Growth Opportunities")
        for i, opp in enumerate(growth_ops, 1):
            st.success(f"**{i}.** {opp}")

        st.markdown("---")
        st.subheader("Segmentation Analysis")
        try:
            segments = segment_customers(df_filtered)
            for segment_name, segment_data in segments.items():
                st.write(f"**{segment_name.upper()}** ({len(segment_data)} products)")
                st.dataframe(segment_data.head(5))
        except Exception as e:
            st.warning(f"Could not generate segmentation: {e}")

    with tab4:
        st.subheader("Advanced Analytics")

        col1, col2 = st.columns(2)
        with col1:
            st.write("### Sales Forecast (30 Days)")
            forecast = forecast_sales(df_filtered, periods=30)
            if len(forecast) > 0:
                st.line_chart(forecast)
            else:
                st.info("Insufficient data for forecast")

        with col2:
            st.write("### Anomaly Detection")
            anomalies = detect_anomalies(df_filtered)
            if len(anomalies) > 0:
                st.warning(f"Identified {len(anomalies)} anomalies in sales data")
                st.dataframe(anomalies[['date', 'sales']].head(10))
            else:
                st.success("No anomalies detected")

        st.markdown("---")
        st.write("### Customer Lifetime Value by Region")
        try:
            clv = calculate_clv(df_filtered)
            clv_df = pd.DataFrame(clv).T
            st.dataframe(clv_df.sort_values('estimated_clv', ascending=False))
        except Exception as e:
            st.warning(f"Could not calculate CLV: {e}")

    with tab5:
        st.subheader("Export Reports")
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("Export Detailed Report (Excel)", key="excel_export"):
                try:
                    export_path = Path("temp_detailed_report.xlsx")
                    export_to_excel(df_filtered, kpis, recommendations + growth_ops, export_path)
                    with open(export_path, "rb") as f:
                        st.download_button(
                            label="Download Excel Report",
                            data=f.read(),
                            file_name="detailed_report.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )
                    st.success("✓ Report generated")
                except Exception as e:
                    st.error(f"Export failed: {e}")

        with col2:
            if st.button("Export Aggregated Metrics", key="agg_export"):
                try:
                    export_path = Path("temp_aggregated.xlsx")
                    export_aggregated_report(df_filtered, export_path)
                    with open(export_path, "rb") as f:
                        st.download_button(
                            label="Download Metrics",
                            data=f.read(),
                            file_name="aggregated_metrics.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )
                    st.success("✓ Metrics exported")
                except Exception as e:
                    st.error(f"Export failed: {e}")

        with col3:
            csv = df_filtered.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="sales_data.csv",
                mime="text/csv",
            )

        st.markdown("---")
        st.subheader("Raw Data")
        st.dataframe(df_filtered, use_container_width=True, height=400)

    with tab6:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown(
                """
            ## About AVACI Analytics
            
            **AVACI** is an enterprise-grade business analytics platform designed to compete with industry leaders like Tableau, PowerBI, and Amazon QuickSight.
            
            ### Core Capabilities
            - **Advanced Analytics**: 30-day forecasting, anomaly detection, product segmentation
            - **AI-Powered Insights**: Automated recommendations based on your data patterns
            - **Growth Intelligence**: Identify expansion opportunities and untapped markets
            - **Multi-Format Export**: Excel workbooks, CSV, and high-resolution PNG charts
            - **Data Integrity**: Built-in validation with real-time quality reporting
            
            ### Analytics Modules
            - Sales and profit analysis with drill-down capabilities
            - Regional performance benchmarking
            - Product lifecycle management and segmentation
            - Customer lifetime value estimation by region
            - Margin analysis with health scoring
            - Trend forecasting with statistical confidence
            
            ### Technical Stack
            - **Backend**: Python 3.14 with pandas, SciPy, matplotlib
            - **Frontend**: Streamlit for real-time interactive dashboards
            - **Data Processing**: Vectorized operations for 1M+ record datasets
            - **Export Engine**: Multi-sheet Excel workbooks with custom formatting
            
            ### Getting Started
            Your data CSV requires these columns:
            - **date** — Transaction date (YYYY-MM-DD format)
            - **region** — Geographic region identifier
            - **product** — Product or SKU name
            - **sales** — Revenue amount per transaction
            - **cost** — Cost of goods per transaction
            - **units** — Quantity sold
            """  
            )
        with col2:
            st.info(
                """**Platform Status**
                
                ✓ Ready for Production
                ✓ Optimized Performance
                ✓ Enterprise Features
                ✓ Hackathon-Ready
                
                Version: 1.0.0
                """
            )


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"An error occurred: {e}")
        logger.error(f"Dashboard error: {e}", exc_info=True)

