from pathlib import Path
from typing import List

def render_summary(kpis: dict, recommendations: List[str]) -> str:
    lines = [
        "Business Analytics Automation Report",
        "=================================",
        f"Total records processed: {kpis['records']}",
        f"Total sales: ${kpis['total_sales']:.2f}",
        f"Total profit: ${kpis['total_profit']:.2f}",
        f"Average order value: ${kpis['avg_order_value']:.2f}",
        f"Best performing region: {kpis['best_region']}",
        f"Top product by sales: {kpis['top_product']}",
        f"Best product margin: {kpis.get('best_margin_product', 'N/A')}",
        f"Worst region margin: {kpis.get('worst_margin_region', 'N/A')}",
    ]
    if recommendations:
        lines.append("")
        lines.append("Recommendations:")
        for index, recommendation in enumerate(recommendations, start=1):
            lines.append(f"{index}. {recommendation}")
    return "\n".join(lines)


def save_summary(summary: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(summary, encoding="utf-8")
