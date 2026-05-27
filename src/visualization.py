from pathlib import Path
from typing import Optional
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import numpy as np
from .logger import logger

plt.style.use("seaborn-v0_8-darkgrid")


def save_figure(fig: plt.Figure, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"Saved figure: {output_path}")


def plot_sales_by_region(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    region_sales = df.groupby("region")["sales"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.Set3(np.linspace(0, 1, len(region_sales)))
    region_sales.plot(kind="bar", color=colors, ax=ax, edgecolor="black", linewidth=1.2)
    ax.set_title("Total Sales by Region", fontsize=14, fontweight="bold")
    ax.set_ylabel("Sales ($)", fontsize=12)
    ax.set_xlabel("Region", fontsize=12)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x/1000:.0f}K"))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_sales_trend(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    sales_trend = df.groupby("date")["sales"].sum().sort_index()
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(sales_trend.index, sales_trend.values, marker="o", linewidth=2, markersize=5, color="#2978b5")
    ax.fill_between(sales_trend.index, sales_trend.values, alpha=0.3, color="#2978b5")
    ax.set_title("Sales Trend Over Time", fontsize=14, fontweight="bold")
    ax.set_ylabel("Sales ($)", fontsize=12)
    ax.set_xlabel("Date", fontsize=12)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_profit_by_product(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    profit_by_product = df.groupby("product")["profit"].sum().sort_values(ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(profit_by_product)))
    profit_by_product.plot(kind="barh", color=colors, ax=ax, edgecolor="black", linewidth=1.2)
    ax.set_title("Top 15 Products by Profit", fontsize=14, fontweight="bold")
    ax.set_xlabel("Profit ($)", fontsize=12)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x/1000:.0f}K"))
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_units_by_product(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    units_by_product = df.groupby("product")["units"].sum().sort_values(ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(units_by_product)))
    units_by_product.plot(kind="barh", color=colors, ax=ax, edgecolor="black", linewidth=1.2)
    ax.set_title("Top 15 Products by Units Sold", fontsize=14, fontweight="bold")
    ax.set_xlabel("Units", fontsize=12)
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_profit_margin_by_product(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    df_copy = df.copy()
    df_copy["margin"] = (df_copy["sales"] - df_copy["cost"]) / df_copy["sales"] * 100
    margin_by_product = df_copy.groupby("product")["margin"].mean().sort_values(ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["green" if x > 30 else "orange" if x > 15 else "red" for x in margin_by_product.values]
    margin_by_product.plot(kind="barh", color=colors, ax=ax, edgecolor="black", linewidth=1.2)
    ax.set_title("Profit Margin by Product (Top 15)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Margin (%)", fontsize=12)
    ax.axvline(x=30, color="green", linestyle="--", alpha=0.5, label="Healthy (30%)")
    ax.legend()
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_sales_vs_cost_by_region(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    region_summary = df.groupby("region").agg({"sales": "sum", "cost": "sum"}).sort_values("sales", ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(region_summary))
    width = 0.35
    ax.bar(x - width/2, region_summary["sales"], width, label="Sales", color="#5cb85c", edgecolor="black")
    ax.bar(x + width/2, region_summary["cost"], width, label="Cost", color="#d9534f", edgecolor="black")
    ax.set_title("Sales vs Cost by Region", fontsize=14, fontweight="bold")
    ax.set_ylabel("Amount ($)", fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(region_summary.index, rotation=45, ha="right")
    ax.legend()
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x/1000:.0f}K"))
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_heatmap_region_product(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    heatmap_data = df.pivot_table(values="sales", index="product", columns="region", aggfunc="sum", fill_value=0)
    top_products = heatmap_data.sum(axis=1).nlargest(10).index
    heatmap_data = heatmap_data.loc[top_products]
    
    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(heatmap_data.values, cmap="YlOrRd", aspect="auto")
    ax.set_xticks(np.arange(len(heatmap_data.columns)))
    ax.set_yticks(np.arange(len(heatmap_data.index)))
    ax.set_xticklabels(heatmap_data.columns, rotation=45, ha="right")
    ax.set_yticklabels(heatmap_data.index)
    ax.set_title("Sales Heatmap: Top Products by Region", fontsize=14, fontweight="bold")
    plt.colorbar(im, ax=ax, label="Sales ($)")
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_cumulative_profit(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    df_copy = df.copy().sort_values("date")
    df_copy["cumulative_profit"] = (df_copy["sales"] - df_copy["cost"]).cumsum()
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df_copy["date"], df_copy["cumulative_profit"], linewidth=2.5, color="#2978b5")
    ax.fill_between(df_copy["date"], df_copy["cumulative_profit"], alpha=0.3, color="#2978b5")
    ax.set_title("Cumulative Profit Over Time", fontsize=14, fontweight="bold")
    ax.set_ylabel("Cumulative Profit ($)", fontsize=12)
    ax.set_xlabel("Date", fontsize=12)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x/1000:.0f}K"))
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig
