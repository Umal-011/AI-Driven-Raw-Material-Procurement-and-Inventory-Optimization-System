"""
Module 2: Raw Material Price Prediction
Predicts future price trends using moving averages and trend analysis.
Status: ~60% — basic statistical prediction done. ML regression (XGBoost/ARIMA) is TODO.
"""

import json
import math


def exponential_moving_average(values, alpha=0.3):
    """Exponential Moving Average (EMA)."""
    ema = [values[0]]
    for v in values[1:]:
        ema.append(alpha * v + (1 - alpha) * ema[-1])
    return [round(e, 2) for e in ema]


def compute_volatility(values, window=6):
    """Rolling standard deviation as a volatility proxy."""
    if len(values) < window:
        return 0.0
    recent = values[-window:]
    mean = sum(recent) / window
    variance = sum((v - mean) ** 2 for v in recent) / window
    return round(math.sqrt(variance), 2)


def rsi(values, period=14):
    """
    Relative Strength Index — indicates overbought/oversold conditions.
    TODO: Use this to generate buy/sell signals in procurement decisions.
    """
    if len(values) < period + 1:
        return None
    gains, losses = [], []
    for i in range(1, len(values)):
        diff = values[i] - values[i - 1]
        gains.append(max(0, diff))
        losses.append(max(0, -diff))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 1)


def predict_prices(history_values, periods_ahead=6):
    """
    Predict future prices using EMA extrapolation + trend.
    
    TODO: Replace with ARIMA or XGBoost for production use.
    TODO: Integrate external market signals (commodity indices, forex rates).
    """
    if len(history_values) < 6:
        return {"error": "Insufficient price history"}

    ema = exponential_moving_average(history_values, alpha=0.25)
    # Compute trend from last 6 months of EMA
    recent_ema = ema[-6:]
    slope = (recent_ema[-1] - recent_ema[0]) / 5  # avg change per period

    predictions = []
    last = ema[-1]
    for i in range(1, periods_ahead + 1):
        pred = last + slope * i
        # Add slight mean-reversion dampening
        mean_price = sum(history_values) / len(history_values)
        pred = pred * 0.85 + mean_price * 0.15
        predictions.append(round(max(0, pred), 2))

    volatility = compute_volatility(history_values)
    rsi_val = rsi(history_values)
    current_price = history_values[-1]
    predicted_avg = sum(predictions) / len(predictions)

    if predicted_avg > current_price * 1.05:
        signal = "BUY NOW"
        signal_reason = "Prices projected to rise — purchase before increase"
        signal_color = "red"
    elif predicted_avg < current_price * 0.95:
        signal = "WAIT"
        signal_reason = "Prices expected to fall — delay procurement if inventory allows"
        signal_color = "green"
    else:
        signal = "NEUTRAL"
        signal_reason = "Prices expected to remain stable"
        signal_color = "yellow"

    # RSI override
    if rsi_val and rsi_val > 70:
        signal = "WAIT"
        signal_reason = "RSI indicates overbought — prices may correct downward"
        signal_color = "green"
    elif rsi_val and rsi_val < 30:
        signal = "BUY NOW"
        signal_reason = "RSI indicates oversold — current prices are attractive"
        signal_color = "red"

    return {
        "predictions": predictions,
        "current_price": current_price,
        "ema": ema,
        "volatility": volatility,
        "rsi": rsi_val,
        "price_signal": signal,
        "signal_reason": signal_reason,
        "signal_color": signal_color,
        "pct_change_expected": round((predicted_avg - current_price) / current_price * 100, 2),
        "method": "EMA Extrapolation + Trend Analysis",
        "note": "TODO: Upgrade to ARIMA / XGBoost with external market data"
    }


def run_all_price_predictions(data_path="data/procurement_data.json"):
    """Run price predictions for all materials."""
    with open(data_path) as f:
        data = json.load(f)

    results = {}
    for material, history in data["price_history"].items():
        values = [h["price"] for h in history]
        dates = [h["date"] for h in history]
        result = predict_prices(values)
        result["history_dates"] = dates
        result["history_values"] = values
        results[material] = result
        print(f"[Price] {material}: Signal={result['price_signal']} | "
              f"RSI={result['rsi']} | Expected Δ={result['pct_change_expected']}%")

    return results


if __name__ == "__main__":
    run_all_price_predictions()
