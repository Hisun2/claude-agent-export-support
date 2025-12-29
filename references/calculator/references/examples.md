# Calculator Usage Examples

## Example 1: CAGR Calculation

**Scenario:** Calculate CAGR for Coffee market in South Korea (2020-2024)

**Input:**
```json
{
  "operation": "cagr",
  "data": "[{\"year\": 2020, \"revenue\": 1000}, {\"year\": 2021, \"revenue\": 1100}, {\"year\": 2022, \"revenue\": 1250}, {\"year\": 2023, \"revenue\": 1400}, {\"year\": 2024, \"revenue\": 1500}]",
  "parameters": "{\"year_column\": \"year\", \"value_column\": \"revenue\", \"start_year\": 2020, \"end_year\": 2024}"
}
```

**Output:**
```json
{
  "success": true,
  "operation": "cagr",
  "result": {
    "cagr_percentage": 10.67,
    "start_year": 2020,
    "end_year": 2024,
    "start_value": 1000,
    "end_value": 1500,
    "num_years": 4,
    "description": "CAGR from 2020 to 2024 is 10.67%"
  }
}
```

## Example 2: Growth Rate Analysis

**Scenario:** Analyze year-over-year growth rates

**Input:**
```json
{
  "operation": "growth_rate",
  "data": "[{\"year\": 2020, \"revenue\": 1000}, {\"year\": 2021, \"revenue\": 1100}, {\"year\": 2022, \"revenue\": 1250}, {\"year\": 2023, \"revenue\": 1400}, {\"year\": 2024, \"revenue\": 1500}]",
  "parameters": "{\"year_column\": \"year\", \"value_column\": \"revenue\"}"
}
```

**Output:**
```json
{
  "success": true,
  "operation": "growth_rate",
  "result": {
    "growth_rates": [
      {"year": 2021, "value": 1100, "previous_value": 1000, "growth_rate_percentage": 10.0},
      {"year": 2022, "value": 1250, "previous_value": 1100, "growth_rate_percentage": 13.64},
      {"year": 2023, "value": 1400, "previous_value": 1250, "growth_rate_percentage": 12.0},
      {"year": 2024, "value": 1500, "previous_value": 1400, "growth_rate_percentage": 7.14}
    ],
    "average_growth_rate": 10.70,
    "description": "Average growth rate is 10.70%"
  }
}
```

## Example 3: Market Forecast

**Scenario:** Forecast market size for 2025-2027

**Input:**
```json
{
  "operation": "forecast",
  "data": "[{\"year\": 2020, \"revenue\": 1000}, {\"year\": 2021, \"revenue\": 1100}, {\"year\": 2022, \"revenue\": 1250}, {\"year\": 2023, \"revenue\": 1400}, {\"year\": 2024, \"revenue\": 1500}]",
  "parameters": "{\"year_column\": \"year\", \"value_column\": \"revenue\", \"target_years\": [2025, 2026, 2027]}"
}
```

**Output:**
```json
{
  "success": true,
  "operation": "forecast",
  "result": {
    "forecasts": [
      {"year": 2025, "predicted_value": 1615.0},
      {"year": 2026, "predicted_value": 1730.0},
      {"year": 2027, "predicted_value": 1845.0}
    ],
    "model": {
      "slope": 115.0,
      "intercept": -230385.0,
      "equation": "y = 115.00x + -230385.00"
    },
    "description": "Forecasted 3 years using linear regression"
  }
}
```

## Example 4: Average Calculation

**Scenario:** Calculate average market size

**Input:**
```json
{
  "operation": "average",
  "data": "[{\"year\": 2020, \"revenue\": 1000}, {\"year\": 2021, \"revenue\": 1100}, {\"year\": 2022, \"revenue\": 1250}, {\"year\": 2023, \"revenue\": 1400}, {\"year\": 2024, \"revenue\": 1500}]",
  "parameters": "{\"column\": \"revenue\"}"
}
```

**Output:**
```json
{
  "success": true,
  "operation": "average",
  "result": {
    "average": 1250.0,
    "column": "revenue",
    "count": 5,
    "description": "Average of revenue is 1250.00"
  }
}
```

## Example 5: Percentage Analysis

**Scenario:** Calculate market segment percentages

**Input:**
```json
{
  "operation": "percentage",
  "data": "[{\"segment\": \"At-home\", \"revenue\": 1200}, {\"segment\": \"Out-of-home\", \"revenue\": 300}]",
  "parameters": "{\"column\": \"revenue\"}"
}
```

**Output:**
```json
{
  "success": true,
  "operation": "percentage",
  "result": {
    "percentages": [
      {"index": 0, "value": 1200, "percentage": 80.0},
      {"index": 1, "value": 300, "percentage": 20.0}
    ],
    "total": 1500,
    "description": "Calculated percentages relative to total 1500.00"
  }
}
```
