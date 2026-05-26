from pathlib import Path

import pandas as pd
from .analysis import compute_recommendations
from .report import render_summary, save_summary
from .visualization import (
    plot_profit_by_product,
    plot_sales_by_region,
    plot_sales_trend,
    plot_units_by_product,
)

def load_data(data_path: Path) -> pd.DataFrame:
    df = pd.read_csv(data_path, parse_dates=["date"])
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["sales"] = pd.to_numeric(df["sales"], errors="coerce").fillna(0)
    df["cost"] = pd.to_numeric(df["cost"], errors="coerce").fillna(0)
    df["units"] = pd.to_numeric(df["units"], errors="coerce").fillna(0)
    df["profit"] = df["sales"] - df["cost"]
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
    return {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "avg_order_value": avg_order_value,
        "best_region": best_region,
        "top_product": top_product,
        "best_margin_product": best_margin_product,
        "worst_margin_region": worst_margin_region,
        "records": len(df),
    }


def run_pipeline(data_path: Path, report_path: Path, chart_path: Path) -> None:
    df = load_data(data_path)
    df = clean_data(df)
    kpis = compute_kpis(df)
    recommendations = compute_recommendations(df, kpis)
    summary = render_summary(kpis, recommendations)
    save_summary(summary, report_path)
    plot_sales_by_region(df, chart_path)
    output_dir = chart_path.parent
    plot_sales_trend(df, output_dir / "sales_trend.png")
    plot_profit_by_product(df, output_dir / "profit_by_product.png")
    plot_units_by_product(df, output_dir / "units_by_product.png")
