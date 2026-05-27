from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
from .logger import logger


def forecast_sales(df: pd.DataFrame, periods: int = 30) -> pd.DataFrame:
    """Simple exponential smoothing forecast."""
    daily_sales = df.groupby("date")["sales"].sum().sort_index()
    if len(daily_sales) < 3:
        return pd.DataFrame()
    
    alpha = 0.2
    forecast = [daily_sales.iloc[-1]]
    for _ in range(periods):
        forecast.append(alpha * forecast[-1] + (1 - alpha) * daily_sales.iloc[-1])
    
    logger.info(f"Generated {periods}-day sales forecast")
    return pd.DataFrame({"forecast": forecast[1:]})


def detect_anomalies(df: pd.DataFrame, window: int = 7) -> pd.DataFrame:
    """Detect sales anomalies using rolling statistics."""
    daily_sales = df.groupby("date")["sales"].sum().sort_index()
    if len(daily_sales) < window:
        return pd.DataFrame()
    
    rolling_mean = daily_sales.rolling(window=window).mean()
    rolling_std = daily_sales.rolling(window=window).std()
    
    anomalies = pd.DataFrame({
        "date": daily_sales.index,
        "sales": daily_sales.values,
        "rolling_mean": rolling_mean.values,
        "is_anomaly": (np.abs(daily_sales.values - rolling_mean.values) > 2 * rolling_std.values),
    })
    
    anomaly_count = anomalies["is_anomaly"].sum()
    logger.info(f"Detected {anomaly_count} sales anomalies")
    return anomalies[anomalies["is_anomaly"]]


def segment_customers(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Segment by RFM-like metrics (Recency, Frequency, Monetary)."""
    product_stats = df.groupby("product").agg({
        "date": lambda x: (df["date"].max() - x.max()).days,  # recency
        "sales": ["count", "sum"],  # frequency, monetary
    }).round(2)
    
    product_stats.columns = ["recency_days", "frequency", "total_revenue"]
    
    # Segment by total revenue
    segments = {
        "premium": product_stats[product_stats["total_revenue"] > product_stats["total_revenue"].quantile(0.75)],
        "standard": product_stats[
            (product_stats["total_revenue"] > product_stats["total_revenue"].quantile(0.25))
            & (product_stats["total_revenue"] <= product_stats["total_revenue"].quantile(0.75))
        ],
        "emerging": product_stats[product_stats["total_revenue"] <= product_stats["total_revenue"].quantile(0.25)],
    }
    
    logger.info(f"Segmented {len(product_stats)} products into 3 tiers")
    return {k: v for k, v in segments.items() if len(v) > 0}


def calculate_clv(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate Customer Lifetime Value metrics per region."""
    df_copy = df.copy()
    df_copy["profit_margin"] = (df_copy["sales"] - df_copy["cost"]) / df_copy["sales"]
    
    clv_by_region = df_copy.groupby("region").agg({
        "profit_margin": "mean",
        "sales": "sum",
        "units": "sum",
    }).round(3)
    
    clv_by_region["estimated_clv"] = clv_by_region["sales"] * clv_by_region["profit_margin"]
    
    logger.info(f"Calculated CLV metrics for {len(clv_by_region)} regions")
    return clv_by_region.to_dict("index")


def calculate_cohort_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze sales trends by product cohorts over time."""
    df_copy = df.copy()
    df_copy["year_month"] = df_copy["date"].dt.to_period("M")
    
    cohort = df_copy.groupby(["product", "year_month"])["sales"].sum().reset_index()
    cohort = cohort.pivot(index="product", columns="year_month", values="sales").fillna(0)
    
    logger.info(f"Generated cohort analysis for {len(cohort)} products")
    return cohort


def identify_growth_opportunities(df: pd.DataFrame, kpis: dict) -> List[str]:
    """Identify untapped growth opportunities."""
    opportunities = []
    
    # Underperforming regions
    region_sales = df.groupby("region")["sales"].sum()
    avg_region_sales = region_sales.mean()
    underperformers = region_sales[region_sales < avg_region_sales * 0.7].index.tolist()
    if underperformers:
        opportunities.append(f"Expand in underperforming regions: {', '.join(underperformers)}")
    
    # High-potential products
    product_growth = df.groupby("product").agg({"sales": "sum", "units": "count"})
    product_growth["revenue_per_unit"] = product_growth["sales"] / product_growth["units"]
    high_potential = product_growth[product_growth["revenue_per_unit"] > product_growth["revenue_per_unit"].quantile(0.75)]
    if len(high_potential) > 0:
        opportunities.append(f"Scale high-margin products: {', '.join(high_potential.index.tolist()[:3])}")
    
    # Cross-sell opportunities
    region_product_pairs = df.groupby(["region", "product"]).size().reset_index(name="count")
    sparse_pairs = region_product_pairs[region_product_pairs["count"] < 2]
    if len(sparse_pairs) > 0:
        opportunities.append(f"Explore {len(sparse_pairs)} untapped region-product combinations")
    
    logger.info(f"Identified {len(opportunities)} growth opportunities")
    return opportunities
