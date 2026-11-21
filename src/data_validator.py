"""
GridWise India - Data Validator
===============================
Provides comprehensive schema and data quality validation checks for
electricity consumption, generation, demand, and power plant datasets.
"""

import os
import sys

# Ensure project root is in sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from src.utilities import logger, STATE_NAME_MAPPING, STATE_TO_REGION


class DataValidator:
    """Automated data quality verification engine."""

    def __init__(self):
        self.validation_results = {}

    def validate_columns(self, df: pd.DataFrame, required_cols: List[str], dataset_name: str) -> bool:
        """Verifies that all required columns are present in DataFrame."""
        missing = [col for col in required_cols if col not in df.columns]
        passed = len(missing) == 0
        self.validation_results[f"{dataset_name}_columns"] = {
            "status": "PASS" if passed else "FAIL",
            "missing_columns": missing,
            "total_columns": len(df.columns)
        }
        if not passed:
            logger.error(f"[{dataset_name}] Missing required columns: {missing}")
        else:
            logger.info(f"[{dataset_name}] Schema column check PASSED.")
        return passed

    def check_duplicates(self, df: pd.DataFrame, subset: List[str], dataset_name: str) -> int:
        """Identifies duplicate rows based on key columns."""
        dup_count = int(df.duplicated(subset=subset).sum())
        passed = dup_count == 0
        self.validation_results[f"{dataset_name}_duplicates"] = {
            "status": "PASS" if passed else "WARNING",
            "duplicate_count": dup_count,
            "checked_keys": subset
        }
        if dup_count > 0:
            logger.warning(f"[{dataset_name}] Found {dup_count} duplicate records for keys: {subset}")
        else:
            logger.info(f"[{dataset_name}] No duplicate records detected.")
        return dup_count

    def check_null_values(self, df: pd.DataFrame, critical_cols: List[str], dataset_name: str) -> Dict[str, int]:
        """Checks for missing/null values in critical fields."""
        null_counts = {col: int(df[col].isnull().sum()) for col in critical_cols if col in df.columns}
        total_nulls = sum(null_counts.values())
        passed = total_nulls == 0
        self.validation_results[f"{dataset_name}_nulls"] = {
            "status": "PASS" if passed else "FAIL",
            "null_breakdown": null_counts,
            "total_nulls": total_nulls
        }
        if not passed:
            logger.warning(f"[{dataset_name}] Detected null values: {null_counts}")
        else:
            logger.info(f"[{dataset_name}] Null value check PASSED.")
        return null_counts

    def validate_numeric_ranges(self, df: pd.DataFrame, column: str, min_val: float, max_val: float, dataset_name: str) -> Tuple[bool, int]:
        """Ensures numeric values fall within physically realistic non-negative limits."""
        if column not in df.columns:
            return False, 0
        invalid_mask = (df[column] < min_val) | (df[column] > max_val)
        violations = int(invalid_mask.sum())
        passed = violations == 0
        self.validation_results[f"{dataset_name}_{column}_range"] = {
            "status": "PASS" if passed else "FAIL",
            "allowed_range": [min_val, max_val],
            "violations_count": violations,
            "min_observed": float(df[column].min()) if len(df) > 0 else None,
            "max_observed": float(df[column].max()) if len(df) > 0 else None
        }
        if not passed:
            logger.error(f"[{dataset_name}] Range violation in {column}: {violations} records out of bounds [{min_val}, {max_val}]")
        else:
            logger.info(f"[{dataset_name}] Range validation for '{column}' PASSED.")
        return passed, violations

    def detect_outliers_iqr(self, df: pd.DataFrame, column: str, dataset_name: str, k: float = 1.5) -> Tuple[int, float, float]:
        """Detects statistical outliers using Interquartile Range (IQR)."""
        if column not in df.columns or len(df) == 0:
            return 0, 0.0, 0.0
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - k * iqr
        upper_bound = q3 + k * iqr
        outlier_count = int(((df[column] < lower_bound) | (df[column] > upper_bound)).sum())
        self.validation_results[f"{dataset_name}_{column}_outliers"] = {
            "q1": float(q1),
            "q3": float(q3),
            "iqr": float(iqr),
            "lower_bound": float(lower_bound),
            "upper_bound": float(upper_bound),
            "outlier_count": outlier_count
        }
        logger.info(f"[{dataset_name}] Column '{column}': {outlier_count} IQR outliers detected outside [{lower_bound:.2f}, {upper_bound:.2f}]")
        return outlier_count, lower_bound, upper_bound

    def validate_state_region_mapping(self, df: pd.DataFrame, state_col: str, region_col: str, dataset_name: str) -> int:
        """Verifies state-to-region mapping consistency against official definitions."""
        mismatches = 0
        for _, row in df[[state_col, region_col]].drop_duplicates().iterrows():
            expected_reg = STATE_TO_REGION.get(row[state_col])
            if expected_reg and expected_reg != row[region_col]:
                mismatches += 1
                logger.warning(f"[{dataset_name}] Mapping mismatch: State '{row[state_col]}' mapped to '{row[region_col]}', expected '{expected_reg}'")
        passed = mismatches == 0
        self.validation_results[f"{dataset_name}_state_region_consistency"] = {
            "status": "PASS" if passed else "FAIL",
            "mismatch_count": mismatches
        }
        return mismatches

    def get_summary_report(self) -> Dict[str, Any]:
        """Returns the dictionary of all executed validation tests."""
        total_tests = len(self.validation_results)
        failures = sum(1 for v in self.validation_results.values() if isinstance(v, dict) and v.get("status") == "FAIL")
        warnings = sum(1 for v in self.validation_results.values() if isinstance(v, dict) and v.get("status") == "WARNING")
        passes = sum(1 for v in self.validation_results.values() if isinstance(v, dict) and v.get("status") == "PASS")
        return {
            "total_checks": total_tests,
            "passed": passes,
            "failed": failures,
            "warnings": warnings,
            "details": self.validation_results
        }
