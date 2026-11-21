"""
GridWise India - Utilities Module
=================================
Common helper functions for data formatting, financial year calculations,
logging, mathematical conversions, and visualization styling.
"""

import os
import logging
from datetime import datetime
import pandas as pd
import numpy as np

# Configure standard logging
LOG_FORMAT = "%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
logger = logging.getLogger("GridWiseIndia")

# Official State / UT Standard Mapping Dictionary
STATE_NAME_MAPPING = {
    "UP": "Uttar Pradesh",
    "Uttar Pradesh": "Uttar Pradesh",
    "HP": "Himachal Pradesh",
    "Himachal Pradesh": "Himachal Pradesh",
    "J&K": "Jammu and Kashmir",
    "Jammu and Kashmir": "Jammu and Kashmir",
    "Jammu & Kashmir": "Jammu and Kashmir",
    "DNH": "Dadra and Nagar Haveli and Daman and Diu",
    "Dadra and Nagar Haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "Daman and Diu": "Dadra and Nagar Haveli and Daman and Diu",
    "Dadra and Nagar Haveli and Daman and Diu": "Dadra and Nagar Haveli and Daman and Diu",
    "Pondy": "Puducherry",
    "Pondicherry": "Puducherry",
    "Puducherry": "Puducherry",
    "MP": "Madhya Pradesh",
    "Madhya Pradesh": "Madhya Pradesh",
    "Punjab": "Punjab",
    "Haryana": "Haryana",
    "Rajasthan": "Rajasthan",
    "Delhi": "Delhi",
    "Uttarakhand": "Uttarakhand",
    "Uttaranchal": "Uttarakhand",
    "Chandigarh": "Chandigarh",
    "Chhattisgarh": "Chhattisgarh",
    "Gujarat": "Gujarat",
    "Maharashtra": "Maharashtra",
    "Goa": "Goa",
    "Andhra Pradesh": "Andhra Pradesh",
    "Telangana": "Telangana",
    "Karnataka": "Karnataka",
    "Kerala": "Kerala",
    "Tamil Nadu": "Tamil Nadu",
    "Bihar": "Bihar",
    "Jharkhand": "Jharkhand",
    "Odisha": "Odisha",
    "Orissa": "Odisha",
    "West Bengal": "West Bengal",
    "Sikkim": "Sikkim",
    "Arunachal Pradesh": "Arunachal Pradesh",
    "Assam": "Assam",
    "Manipur": "Manipur",
    "Meghalaya": "Meghalaya",
    "Mizoram": "Mizoram",
    "Nagaland": "Nagaland",
    "Tripura": "Tripura"
}

# Standard Indian Regional Grids
STATE_TO_REGION = {
    "Punjab": "NR", "Haryana": "NR", "Rajasthan": "NR", "Delhi": "NR",
    "Uttar Pradesh": "NR", "Uttarakhand": "NR", "Himachal Pradesh": "NR",
    "Jammu and Kashmir": "NR", "Chandigarh": "NR",
    "Maharashtra": "WR", "Gujarat": "WR", "Madhya Pradesh": "WR",
    "Chhattisgarh": "WR", "Goa": "WR", "Dadra and Nagar Haveli and Daman and Diu": "WR",
    "Tamil Nadu": "SR", "Karnataka": "SR", "Telangana": "SR",
    "Andhra Pradesh": "SR", "Kerala": "SR", "Puducherry": "SR",
    "West Bengal": "ER", "Bihar": "ER", "Odisha": "ER",
    "Jharkhand": "ER", "Sikkim": "ER",
    "Assam": "NER", "Meghalaya": "NER", "Tripura": "NER",
    "Manipur": "NER", "Nagaland": "NER", "Arunachal Pradesh": "NER",
    "Mizoram": "NER"
}

REGION_FULL_NAME = {
    "NR": "Northern Region",
    "WR": "Western Region",
    "SR": "Southern Region",
    "ER": "Eastern Region",
    "NER": "North Eastern Region"
}


def standardize_state_name(raw_name: str) -> str:
    """Standardizes abbreviated or variant state names to canonical official form."""
    if not isinstance(raw_name, str):
        return "Unknown"
    cleaned = raw_name.strip()
    return STATE_NAME_MAPPING.get(cleaned, cleaned)


def get_region_for_state(state_name: str) -> str:
    """Returns canonical electrical grid region code (NR, WR, SR, ER, NER)."""
    canonical_state = standardize_state_name(state_name)
    return STATE_TO_REGION.get(canonical_state, "Unknown")


def date_to_fiscal_year(dt: pd.Timestamp) -> str:
    """Converts a timestamp to Indian Financial Year format (e.g., '2019-20')."""
    year = dt.year if dt.month >= 4 else dt.year - 1
    next_year_suffix = str(year + 1)[-2:]
    return f"{year}-{next_year_suffix}"


def date_to_fiscal_quarter(dt: pd.Timestamp) -> str:
    """
    Returns Indian Financial Quarter:
    Q1: Apr-Jun, Q2: Jul-Sep, Q3: Oct-Dec, Q4: Jan-Mar.
    """
    if dt.month in [4, 5, 6]:
        return "Q1"
    elif dt.month in [7, 8, 9]:
        return "Q2"
    elif dt.month in [10, 11, 12]:
        return "Q3"
    else:
        return "Q4"


def calculate_cagr(start_val: float, end_val: float, periods: float) -> float:
    """Calculates Compound Annual Growth Rate (CAGR) as a percentage."""
    if start_val <= 0 or end_val <= 0 or periods <= 0:
        return 0.0
    return ((end_val / start_val) ** (1.0 / periods) - 1.0) * 100.0


def calculate_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """
    Computes Mean Absolute Percentage Error (MAPE).
    Filters out near-zero values to avoid division by zero.
    """
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    mask = np.abs(y_true) > 1e-6
    if not np.any(mask):
        return 0.0
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100.0)
