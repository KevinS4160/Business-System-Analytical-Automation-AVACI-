from typing import Tuple
import pandas as pd
from .logger import logger


def validate_data(df: pd.DataFrame) -> Tuple[bool, list]:
    """Validate data quality and return status and issues."""
    issues = []

    # Check for required columns
    required_cols = {"date", "region", "product", "sales", "cost", "units"}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        issues.append(f"Missing columns: {missing_cols}")
        logger.error(f"Data validation failed: missing columns {missing_cols}")
        return False, issues

    # Check for null values
    null_cols = df.columns[df.isnull().any()].tolist()
    if null_cols:
        issues.append(f"Null values in columns: {null_cols}")
        logger.warning(f"Data has null values in: {null_cols}")

    # Check for negative sales/cost
    if (df["sales"] < 0).any():
        issues.append("Negative sales values detected")
        logger.warning("Data contains negative sales")
    if (df["cost"] < 0).any():
        issues.append("Negative cost values detected")
        logger.warning("Data contains negative costs")

    # Check for zero cost (unrealistic)
    if (df["cost"] == 0).any():
        issues.append("Zero cost values detected - may be unrealistic")
        logger.warning("Data contains zero cost entries")

    # Check for duplicates
    if df.duplicated().any():
        dup_count = df.duplicated().sum()
        issues.append(f"Found {dup_count} duplicate rows")
        logger.warning(f"Data contains {dup_count} duplicates")

    # Check date range
    if df["date"].nunique() < 2:
        issues.append("Insufficient date range (less than 2 unique dates)")
        logger.warning("Data has insufficient date range")

    is_valid = len(issues) == 0
    if is_valid:
        logger.info(f"Data validation passed for {len(df)} records")
    return is_valid, issues
