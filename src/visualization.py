from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd


def save_figure(fig: plt.Figure, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_sales_by_region(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    region_sales = df.groupby("region")["sales"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    region_sales.plot(kind="bar", color=["#2978b5", "#5cb85c", "#f0ad4e", "#d9534f"], ax=ax)
    ax.set_title("Total Sales by Region")
    ax.set_ylabel("Sales")
    ax.set_xlabel("Region")
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_sales_trend(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    sales_trend = df.groupby("date")["sales"].sum()
    fig, ax = plt.subplots(figsize=(10, 5))
    sales_trend.plot(kind="line", marker="o", ax=ax)
    ax.set_title("Sales Trend Over Time")
    ax.set_ylabel("Sales")
    ax.set_xlabel("Date")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_profit_by_product(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    profit_by_product = df.groupby("product")["profit"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    profit_by_product.plot(kind="bar", color=["#5cb85c", "#2978b5", "#f0ad4e"], ax=ax)
    ax.set_title("Profit by Product")
    ax.set_ylabel("Profit")
    ax.set_xlabel("Product")
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig


def plot_units_by_product(df: pd.DataFrame, output_path: Optional[Path] = None) -> plt.Figure:
    units_by_product = df.groupby("product")["units"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    units_by_product.plot(kind="bar", color=["#f0ad4e", "#2978b5", "#5cb85c"], ax=ax)
    ax.set_title("Units Sold by Product")
    ax.set_ylabel("Units")
    ax.set_xlabel("Product")
    fig.tight_layout()
    if output_path:
        save_figure(fig, output_path)
    return fig
