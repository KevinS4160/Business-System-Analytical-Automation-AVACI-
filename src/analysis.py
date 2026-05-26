from typing import List

import pandas as pd


def compute_recommendations(df: pd.DataFrame, kpis: dict) -> List[str]:
    recommendations: List[str] = []

    average_margin = df["profit"].sum() / df["sales"].sum() if df["sales"].sum() > 0 else 0
    high_profit_products = (
        df.groupby("product")["profit"].sum().sort_values(ascending=False)
    )
    products_need_margin = (
        df.groupby("product").apply(
            lambda g: g["profit"].sum() / g["sales"].sum() if g["sales"].sum() > 0 else 0
        )
    ).sort_values()
    region_sales = df.groupby("region")["sales"].sum().sort_values(ascending=False)
    region_margin = (
        df.groupby("region")["profit"].sum()
        / df.groupby("region")["sales"].sum().replace(0, 1)
    )

    if average_margin < 0.2:
        recommendations.append(
            "Improve pricing or cost control because overall margin is below 20%."
        )
    else:
        recommendations.append(
            "Maintain current profit strategy, and focus on scaling high-margin offerings."
        )

    top_product = high_profit_products.index[0]
    recommendations.append(
        f"Promote the top profit-driving product {top_product} more aggressively."
    )

    if len(products_need_margin) > 0:
        low_margin_product = products_need_margin.index[0]
        recommendations.append(
            f"Review costs and pricing for {low_margin_product} to improve product margin."
        )

    worst_margin_region = region_margin.idxmin()
    recommendations.append(
        f"Investigate the operations and promotions in the {worst_margin_region} region to improve profitability."
    )

    if region_sales.iloc[0] > region_sales.iloc[-1] * 1.5:
        recommendations.append(
            f"The {region_sales.index[0]} region is leading sales; consider replicating its tactics in lower-performing regions."
        )

    if df["units"].sum() > df["sales"].sum() / 50:
        recommendations.append(
            "Increase focus on higher-value product bundles or upsells to raise average order value."
        )

    return recommendations
