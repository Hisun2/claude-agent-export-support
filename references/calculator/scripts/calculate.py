"""
Calculator Script for Claude Skills
Performs financial and statistical calculations on market data
"""

import json
import sys
import pandas as pd
import numpy as np
from io import StringIO
from typing import Dict, Any


def parse_data(data_str: str) -> pd.DataFrame:
    """Parse data string into DataFrame."""
    # Try JSON first
    try:
        data_obj = json.loads(data_str)
        if isinstance(data_obj, list):
            return pd.DataFrame(data_obj)
        elif isinstance(data_obj, dict):
            return pd.DataFrame([data_obj])
        else:
            raise ValueError("Unsupported JSON format")
    except json.JSONDecodeError:
        # Try CSV
        try:
            return pd.read_csv(StringIO(data_str))
        except Exception:
            raise ValueError("Data must be in JSON or CSV format")


def calculate_cagr(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate Compound Annual Growth Rate."""
    year_col = params.get("year_column", "year")
    value_col = params.get("value_column", "revenue")
    start_year = params.get("start_year")
    end_year = params.get("end_year")

    # Filter data
    if start_year and end_year:
        df_filtered = df[
            (df[year_col] >= start_year) & (df[year_col] <= end_year)
        ].sort_values(year_col)
    else:
        df_filtered = df.sort_values(year_col)

    if len(df_filtered) < 2:
        raise ValueError("CAGR requires at least 2 data points")

    # Get values
    start_value = float(df_filtered.iloc[0][value_col])
    end_value = float(df_filtered.iloc[-1][value_col])
    start_year_actual = int(df_filtered.iloc[0][year_col])
    end_year_actual = int(df_filtered.iloc[-1][year_col])
    num_years = end_year_actual - start_year_actual

    # Calculate CAGR: ((End Value / Start Value) ^ (1 / Number of Years)) - 1
    cagr = (pow(end_value / start_value, 1 / num_years) - 1) * 100

    return {
        "cagr_percentage": round(cagr, 2),
        "start_year": start_year_actual,
        "end_year": end_year_actual,
        "start_value": start_value,
        "end_value": end_value,
        "num_years": num_years,
        "description": f"CAGR from {start_year_actual} to {end_year_actual} is {cagr:.2f}%"
    }


def calculate_growth_rate(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate year-over-year growth rates."""
    year_col = params.get("year_column", "year")
    value_col = params.get("value_column", "revenue")

    df_sorted = df.sort_values(year_col).reset_index(drop=True)
    growth_rates = []

    for i in range(1, len(df_sorted)):
        prev_value = float(df_sorted.iloc[i-1][value_col])
        curr_value = float(df_sorted.iloc[i][value_col])
        year = int(df_sorted.iloc[i][year_col])

        if prev_value != 0:
            growth_rate = ((curr_value - prev_value) / prev_value) * 100
        else:
            growth_rate = 0

        growth_rates.append({
            "year": year,
            "value": curr_value,
            "previous_value": prev_value,
            "growth_rate_percentage": round(growth_rate, 2)
        })

    avg_growth_rate = np.mean([gr["growth_rate_percentage"] for gr in growth_rates])

    return {
        "growth_rates": growth_rates,
        "average_growth_rate": round(avg_growth_rate, 2),
        "description": f"Average growth rate is {avg_growth_rate:.2f}%"
    }


def calculate_forecast(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Forecast future values using linear regression."""
    year_col = params.get("year_column", "year")
    value_col = params.get("value_column", "revenue")
    target_years = params.get("target_years", [])

    if not target_years:
        raise ValueError("Please specify target_years for forecasting")

    # Linear regression
    df_sorted = df.sort_values(year_col)
    years = df_sorted[year_col].values
    values = df_sorted[value_col].values

    # Fit polynomial (degree 1 = linear)
    coefficients = np.polyfit(years, values, 1)
    slope, intercept = coefficients

    # Generate forecasts
    forecasts = []
    for target_year in target_years:
        predicted_value = slope * target_year + intercept
        forecasts.append({
            "year": target_year,
            "predicted_value": round(float(predicted_value), 2)
        })

    return {
        "forecasts": forecasts,
        "model": {
            "slope": round(float(slope), 2),
            "intercept": round(float(intercept), 2),
            "equation": f"y = {slope:.2f}x + {intercept:.2f}"
        },
        "description": f"Forecasted {len(forecasts)} years using linear regression"
    }


def calculate_average(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate average."""
    column = params.get("column", "revenue")
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found")

    avg = df[column].mean()
    return {
        "average": round(float(avg), 2),
        "column": column,
        "count": len(df),
        "description": f"Average of {column} is {avg:.2f}"
    }


def calculate_sum(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate sum."""
    column = params.get("column", "revenue")
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found")

    total = df[column].sum()
    return {
        "sum": round(float(total), 2),
        "column": column,
        "count": len(df),
        "description": f"Sum of {column} is {total:.2f}"
    }


def calculate_percentage(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate percentages."""
    column = params.get("column", "revenue")
    total = params.get("total")

    if not total:
        total = df[column].sum()

    percentages = []
    for idx, row in df.iterrows():
        value = float(row[column])
        percentage = (value / total) * 100 if total != 0 else 0
        percentages.append({
            "index": int(idx),
            "value": value,
            "percentage": round(percentage, 2)
        })

    return {
        "percentages": percentages,
        "total": total,
        "description": f"Calculated percentages relative to total {total:.2f}"
    }


def calculate_ratio(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate ratio between two values."""
    numerator = params.get("numerator")
    denominator = params.get("denominator")

    if numerator is None or denominator is None:
        raise ValueError("Both 'numerator' and 'denominator' are required for ratio calculation")

    # Convert to float
    numerator = float(numerator)
    denominator = float(denominator)

    if denominator == 0:
        raise ValueError("Denominator cannot be zero")

    ratio = numerator / denominator

    return {
        "ratio": round(ratio, 2),
        "numerator": numerator,
        "denominator": denominator,
        "description": f"Ratio of {numerator:.2f} to {denominator:.2f} is {ratio:.2f}"
    }


def calculate_difference(df: pd.DataFrame, params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate difference between two values."""
    value1 = params.get("value1")
    value2 = params.get("value2")

    if value1 is None or value2 is None:
        raise ValueError("Both 'value1' and 'value2' are required for difference calculation")

    # Convert to float
    value1 = float(value1)
    value2 = float(value2)

    difference = value1 - value2
    percentage_diff = (difference / value2) * 100 if value2 != 0 else 0

    return {
        "difference": round(difference, 2),
        "percentage_difference": round(percentage_diff, 2),
        "value1": value1,
        "value2": value2,
        "description": f"Difference between {value1:.2f} and {value2:.2f} is {difference:.2f} ({percentage_diff:.2f}%)"
    }


def main(operation: str, data: str, parameters: str = None):
    """
    Main calculation function.

    Args:
        operation: Type of calculation
        data: JSON or CSV data string
        parameters: JSON parameters string
    """
    try:
        # Parse inputs
        df = parse_data(data)
        params = json.loads(parameters) if parameters else {}

        # Execute operation
        if operation == "cagr":
            result = calculate_cagr(df, params)
        elif operation == "growth_rate":
            result = calculate_growth_rate(df, params)
        elif operation == "forecast":
            result = calculate_forecast(df, params)
        elif operation == "average":
            result = calculate_average(df, params)
        elif operation == "sum":
            result = calculate_sum(df, params)
        elif operation == "percentage":
            result = calculate_percentage(df, params)
        elif operation == "ratio":
            result = calculate_ratio(df, params)
        elif operation == "difference":
            result = calculate_difference(df, params)
        elif operation == "custom":
            # Custom 연산은 ratio로 처리 (호환성)
            result = calculate_ratio(df, params)
        else:
            return {
                "success": False,
                "error": f"Unsupported operation: {operation}. Available: cagr, growth_rate, forecast, average, sum, percentage, ratio, difference"
            }

        return {
            "success": True,
            "operation": operation,
            "result": result
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Calculation error: {str(e)}"
        }


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("사용법: uv run calculate.py <연산> <데이터_json> [파라미터_json]")
        print("예시: uv run calculate.py cagr '[{\"year\":2020,\"revenue\":1000},{\"year\":2024,\"revenue\":1500}]' '{\"year_column\":\"year\",\"value_column\":\"revenue\"}'")
        sys.exit(1)

    operation = sys.argv[1]
    data = sys.argv[2]
    parameters = sys.argv[3] if len(sys.argv) > 3 else None

    result = main(operation, data, parameters)
    print(json.dumps(result, indent=2, ensure_ascii=False))
