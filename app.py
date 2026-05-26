import streamlit as st
from pathlib import Path
import pandas as pd
from src.pipeline import load_data, clean_data, compute_kpis
from src.analysis import compute_recommendations
from src.visualization import (
    plot_profit_by_product,
    plot_sales_by_region,
    plot_sales_trend,
    plot_units_by_product,
)


def format_money(value: float) -> str:
    return f"${value:,.2f}"


def main() -> None:
    st.set_page_config(page_title="Business Analytics Dashboard", layout="wide")
    st.title("Business Analytics Automation Dashboard")

    st.sidebar.header("Data & Controls")
    data_file = st.sidebar.file_uploader("Upload sales CSV", type=["csv"])
    if data_file is None:
        sample_path = Path("data/sample_sales.csv")
        st.sidebar.info("Using sample data from data/sample_sales.csv")
        df = load_data(sample_path)
    else:
        df = pd.read_csv(data_file, parse_dates=["date"])

    df = clean_data(df)
    kpis = compute_kpis(df)
    recommendations = compute_recommendations(df, kpis)

    st.subheader("Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Sales", format_money(kpis["total_sales"]))
    col2.metric("Total Profit", format_money(kpis["total_profit"]))
    col3.metric("Avg Order Value", format_money(kpis["avg_order_value"]))
    col4.metric("Records", str(kpis["records"]))

    st.markdown("---")

    st.subheader("Business Insights")
    insight_col1, insight_col2 = st.columns(2)
    insight_col1.write(f"**Best Region:** {kpis['best_region']}")
    insight_col1.write(f"**Top Product:** {kpis['top_product']}")
    insight_col1.write(f"**Best Margin Product:** {kpis.get('best_margin_product', 'N/A')}")
    insight_col1.write(f"**Worst Margin Region:** {kpis.get('worst_margin_region', 'N/A')}")

    with insight_col2:
        st.write("### Recommended Actions")
        for rec in recommendations:
            st.write(f"- {rec}")

    st.markdown("---")

    st.subheader("Visual Analysis")
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.write("#### Sales by Region")
        st.pyplot(plot_sales_by_region(df))
        st.write("#### Profit by Product")
        st.pyplot(plot_profit_by_product(df))

    with chart_col2:
        st.write("#### Sales Trend")
        st.pyplot(plot_sales_trend(df))
        st.write("#### Units Sold by Product")
        st.pyplot(plot_units_by_product(df))

    st.markdown("---")
    st.subheader("Raw Data")
    st.dataframe(df)


if __name__ == "__main__":
    main()
