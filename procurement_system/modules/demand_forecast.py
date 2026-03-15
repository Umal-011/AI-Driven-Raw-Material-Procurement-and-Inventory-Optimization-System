"""
Module 1: Demand Forecasting
Uses linear regression + seasonal decomposition to forecast future raw material demand.
Status: ~60% implemented — forecasting logic done, advanced ML (LSTM/Prophet) is a TODO.
"""

import json
import math
from datetime import datetime, timedelta


def simple_moving_average(values, window=3):
    """Calculate simple moving average."""
    result = []
    for i in range(len(values)):
        if i < window - 1:
            result.append(None)
        else:
            avg = sum(values[i - window + 1:i + 1]) / window
            result.append(round(avg, 2))
    return result


def linear_trend(values):
    """Fit a linear trend line using least squares."""
    n = len(values)
    x = list(range(n))
    x_mean = sum(x) / n
    y_mean = sum(values) / n
    numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
    denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
    if denominator == 0:
        return 0, y_mean
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean
    return slope, intercept


def detect_seasonality(values, period=12):
    """Simple seasonal index calculation."""
    if len(values) < period:
        return [1.0] * period
    seasonal_sums = [0.0] * period
    seasonal_counts = [0] * period
    for i, v in enumerate(values):
        idx = i % period
        seasonal_sums[idx] += v
        seasonal_counts[idx] += 1
    avg = sum(values) / len(values)
    indices = []
    for i in range(period):
        if seasonal_counts[i] > 0 and avg > 0:
            indices.append(seasonal_sums[i] / seasonal_counts[i] / avg)
        else:
            indices.append(1.0)
    return indices


def forecast_demand(history_values, periods_ahead=6):
    """
    Forecast demand for next N periods.
    Combines linear trend + seasonal adjustment.
    
    TODO: Replace with LSTM or Prophet for improved accuracy.
    """
    if not history_values or len(history_values) < 4:
        return {"error": "Insufficient data for forecasting"}

    slope, intercept = linear_trend(history_values)
    seasonal_idx = detect_seasonality(history_values)
    n = len(history_values)
    forecasts = []
    for i in range(1, periods_ahead + 1):
        x = n + i - 1
        trend_val = intercept + slope * x
        season = seasonal_idx[(n + i - 1) % 12]
        forecast = max(0, round(trend_val * season, 1))
        forecasts.append(forecast)

    # Simple confidence interval (±10% for now)
    # TODO: Use proper prediction intervals from regression
    ci_lower = [round(f * 0.90, 1) for f in forecasts]
    ci_upper = [round(f * 1.10, 1) for f in forecasts]

    avg_recent = sum(history_values[-3:]) / 3
    avg_forecast = sum(forecasts) / len(forecasts)
    trend_label = "Increasing" if avg_forecast > avg_recent * 1.03 else \
                  "Decreasing" if avg_forecast < avg_recent * 0.97 else "Stable"

    return {
        "forecasts": forecasts,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "trend": trend_label,
        "slope_per_period": round(slope, 3),
        "method": "Linear Trend + Seasonal Decomposition",
        "note": "TODO: Upgrade to LSTM/Prophet for higher accuracy"
    }


def run_all_forecasts(data_path="data/procurement_data.json"):
    """Run demand forecasting for all materials."""
    with open(data_path) as f:
        data = json.load(f)

    results = {}
    for material, history in data["demand_history"].items():
        values = [h["demand"] for h in history]
        dates = [h["date"] for h in history]
        result = forecast_demand(values, periods_ahead=6)
        result["history_dates"] = dates
        result["history_values"] = values
        results[material] = result
        print(f"[Demand] {material}: Trend={result.get('trend')} | Next 3mo avg={round(sum(result['forecasts'][:3])/3, 0)}")

    return results


if __name__ == "__main__":
    results = run_all_forecasts()
    print("\nForecasting complete for", len(results), "materials.")
