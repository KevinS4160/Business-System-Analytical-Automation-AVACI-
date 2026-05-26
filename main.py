from pathlib import Path
import argparse
from src.pipeline import run_pipeline

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the business analytics automation pipeline."
    )
    parser.add_argument(
        "--data",
        default="data/sample_sales.csv",
        help="Path to the sales data CSV file.",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        help="Directory to save generated reports and charts.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_path = Path(args.data)
    output_dir = Path(args.output_dir)
    report_path = output_dir / "summary_report.txt"
    chart_path = output_dir / "sales_by_region.png"

    run_pipeline(data_path, report_path, chart_path)
    print(f"Report saved to: {report_path}")
    print(f"Charts saved to: {chart_path.parent}")


if __name__ == "__main__":
    main()
