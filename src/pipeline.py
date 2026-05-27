from pathlib import Path
from typing import Tuple
import pandas as pd
from .analysis import compute_recommendations
from .report import render_summary, save_summary
from .visualization import (
    plot_profit_by_product,
    plot_sales_by_region,
    plot_sales_trend,
    plot_units_by_product,
    plot_profit_margin_by_product,
    plot_sales_vs_cost_by_region,
    plot_heatmap_region_product,
    plot_cumulative_profit,
)
from .validation import validate_data
from .advanced_analytics import (
    forecast_sales,
    detect_anomalies,
    segment_customers,
    calculate_clv,
    identify_growth_opportunities,
)
from .logger import logger
from .export import export_to_excel, export_to_csv, export_aggregated_report


def load_data(data_path: Path) -> pd.DataFrame:
    df = pd.read_csv(data_path, parse_dates=["date"])
    logger.info(f"Loaded data from {data_path}: {len(df)} records")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["sales"] = pd.to_numeric(df["sales"], errors="coerce").fillna(0)
    df["cost"] = pd.to_numeric(df["cost"], errors="coerce").fillna(0)
    df["units"] = pd.to_numeric(df["units"], errors="coerce").fillna(0)
    df["profit"] = df["sales"] - df["cost"]
    logger.info(f"Cleaned data: {len(df)} records retained")
    return df


def compute_kpis(df: pd.DataFrame) -> dict:
    total_sales = df["sales"].sum()
    total_profit = df["profit"].sum()
    avg_order_value = df["sales"].mean()
    best_region = df.groupby("region")["sales"].sum().idxmax()
    top_product = df.groupby("product")["sales"].sum().idxmax()
    margin_by_product = (
        df.groupby("product").apply(
            lambda group: group["profit"].sum() / group["sales"].sum() if group["sales"].sum() > 0 else 0
        )
    )
    best_margin_product = margin_by_product.idxmax()
    region_margin = (
        df.groupby("region")["profit"].sum()
        / df.groupby("region")["sales"].sum().replace(0, 1)
    )
    worst_margin_region = region_margin.idxmin()
    
    kpis = {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "avg_order_value": avg_order_value,
        "best_region": best_region,
        "top_product": top_product,
        "best_margin_product": best_margin_product,
        "worst_margin_region": worst_margin_region,
        "records": len(df),
        "profit_margin": (total_profit / total_sales * 100) if total_sales > 0 else 0,
        "avg_profit_per_transaction": total_profit / len(df) if len(df) > 0 else 0,
    }
    logger.info(f"Computed KPIs: Sales=${total_sales:,.0f}, Profit=${total_profit:,.0f}")
    return kpis


def run_pipeline(
    data_path: Path,
    report_path: Path,
    chart_path: Path,
    output_dir: Path = Path("reports"),
) -> Tuple[pd.DataFrame, dict, list]:
    
    # Load and validate
    df = load_data(data_path)
    is_valid, validation_issues = validate_data(df)
    if not is_valid:
        logger.warning(f"Data validation issues: {validation_issues}")
    
    # Clean
    df = clean_data(df)
    
    # Compute KPIs
    kpis = compute_kpis(df)
    
    # Generate recommendations
    recommendations = compute_recommendations(df, kpis)
    growth_opportunities = identify_growth_opportunities(df, kpis)
    all_recommendations = recommendations + growth_opportunities
    
    # Advanced analytics
    logger.info("Running advanced analytics...")
    anomalies = detect_anomalies(df)
    forecast = forecast_sales(df, periods=30)
    segments = segment_customers(df)
    clv = calculate_clv(df)
    cohort = pd.DataFrame()  # Will compute if needed
    
    # Generate reports
    summary = render_summary(kpis, all_recommendations)
    save_summary(summary, report_path)
    
    # Create visualizations
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Generating visualizations...")
    
    plot_sales_by_region(df, output_dir / "sales_by_region.png")
    plot_sales_trend(df, output_dir / "sales_trend.png")
    plot_profit_by_product(df, output_dir / "profit_by_product.png")
    plot_units_by_product(df, output_dir / "units_by_product.png")
    plot_profit_margin_by_product(df, output_dir / "profit_margin_by_product.png")
    plot_sales_vs_cost_by_region(df, output_dir / "sales_vs_cost_by_region.png")
    plot_heatmap_region_product(df, output_dir / "region_product_heatmap.png")
    plot_cumulative_profit(df, output_dir / "cumulative_profit.png")
    
    # Export reports
    logger.info("Exporting reports...")
    export_to_excel(df, kpis, all_recommendations, output_dir / "detailed_report.xlsx")
    export_to_csv(df, output_dir / "raw_data.csv")
    export_aggregated_report(df, output_dir / "aggregated_metrics.xlsx")
    
    logger.info(f"Pipeline complete. Reports saved to {output_dir}")
    return df, kpis, all_recommendations
