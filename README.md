# Business Analytics Automation Portfolio Project

This portfolio project demonstrates a business analytics automation system using Python and Streamlit.

## What it does

- Loads sample sales data from `data/sample_sales.csv`
- Cleans and transforms the dataset
- Computes business KPIs
- Generates recommendations for improvement
- Creates interactive charts and reports
- Provides a Streamlit front end for exploration

## Files

- `main.py` — command-line pipeline runner
- `app.py` — interactive Streamlit dashboard
- `src/pipeline.py` — ETL and KPI computation logic
- `src/report.py` — summary report generation
- `src/analysis.py` — business insights and recommendations
- `src/visualization.py` — chart generation
- `data/sample_sales.csv` — sample dataset
- `requirements.txt` — project dependencies

## Run locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the pipeline:
   ```bash
   python main.py
   ```
3. Start the interactive dashboard:
   ```bash
   streamlit run app.py
   ```
4. View output in `reports/summary_report.txt` and chart files under `reports/`

## Why this project is portfolio-ready

- Shows data ingestion, cleaning, analysis, visualization, and dashboarding
- Adds business recommendations based on revenue, profit, and margin
- Includes a clean interactive interface for stakeholders
