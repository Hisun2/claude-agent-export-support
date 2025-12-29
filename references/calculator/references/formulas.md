# Calculation Formulas

## CAGR (Compound Annual Growth Rate)

**Formula:**
```
CAGR = ((End Value / Start Value) ^ (1 / Number of Years)) - 1
```

**Example:**
- Start Value (2020): $1,000M
- End Value (2024): $1,500M
- Years: 4

```
CAGR = ((1500 / 1000) ^ (1 / 4)) - 1
     = (1.5 ^ 0.25) - 1
     = 1.1067 - 1
     = 0.1067
     = 10.67%
```

## Year-over-Year Growth Rate

**Formula:**
```
Growth Rate = ((Current Year Value - Previous Year Value) / Previous Year Value) × 100
```

**Example:**
- 2023 Value: $1,200M
- 2024 Value: $1,500M

```
Growth Rate = ((1500 - 1200) / 1200) × 100
            = (300 / 1200) × 100
            = 0.25 × 100
            = 25%
```

## Linear Regression Forecast

**Formula:**
```
y = mx + b
```

Where:
- y = predicted value
- m = slope (calculated using least squares method)
- x = year
- b = y-intercept

**Calculation:**
1. Compute slope: `m = Σ((x - x̄)(y - ȳ)) / Σ(x - x̄)²`
2. Compute intercept: `b = ȳ - m·x̄`
3. Forecast: `y_forecast = m·year_target + b`

## Average (Mean)

**Formula:**
```
Average = Σ(values) / n
```

Where n is the number of values.

## Percentage

**Formula:**
```
Percentage = (Value / Total) × 100
```

**Example:**
- Market Segment Value: $300M
- Total Market: $1,500M

```
Percentage = (300 / 1500) × 100
           = 0.20 × 100
           = 20%
```
