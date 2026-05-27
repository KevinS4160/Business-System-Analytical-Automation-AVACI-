from pathlib import Path
from typing import Optional
import pandas as pd
from .logger import logger


def export_to_excel(df: pd.DataFrame, kpis: dict, recommendations: list, output_path: Path) -> None:
    """Export comprehensive report to Excel with multiple sheets."""
    try:
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Raw Data", index=False)
            
            kpi_df = pd.DataFrame([kpis])
            kpi_df.to_excel(writer, sheet_name="KPIs", index=False)
            
            rec_df = pd.DataFrame({"Recommendations": recommendations})
            rec_df.to_excel(writer, sheet_name="Recommendations", index=False)
            
            summary_df = pd.DataFrame({
                "Metric": ["Total Sales", "Total Profit", "Record Count"],
                "Value": [
                    f"${kpis.get('total_sales', 0):,.2f}",
                    f"${kpis.get('total_profit', 0):,.2f}",
                    str(kpis.get("records", 0)),
                ],
            })
            summary_df.to_excel(writer, sheet_name="Summary", index=False)
        
        logger.info(f"Exported report to Excel: {output_path}")
    except Exception as e:
        logger.error(f"Failed to export Excel: {e}")
        raise


def export_to_csv(df: pd.DataFrame, output_path: Path) -> None:
    """Export raw data to CSV."""
    try:
        df.to_csv(output_path, index=False)
        logger.info(f"Exported data to CSV: {output_path}")
    except Exception as e:
        logger.error(f"Failed to export CSV: {e}")
        raise


def export_aggregated_report(df: pd.DataFrame, output_path: Path) -> None:
    """Export aggregated metrics by region and product."""
    try:
        by_region = df.groupby("region").agg({
            "sales": "sum",
            "cost": "sum",
            "units": "sum",
        }).round(2)
        by_region["profit"] = by_region["sales"] - by_region["cost"]
        by_region["margin%"] = (by_region["profit"] / by_region["sales"] * 100).round(2)
        
        by_product = df.groupby("product").agg({
            "sales": "sum",
            "cost": "sum",
            "units": "sum",
        }).round(2)
        by_product["profit"] = by_product["sales"] - by_product["cost"]
        by_product["margin%"] = (by_product["profit"] / by_product["sales"] * 100).round(2)
        
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            by_region.to_excel(writer, sheet_name="By Region")
            by_product.to_excel(writer, sheet_name="By Product")
        
        logger.info(f"Exported aggregated report: {output_path}")
    except Exception as e:
        logger.error(f"Failed to export aggregated report: {e}")
        raise
