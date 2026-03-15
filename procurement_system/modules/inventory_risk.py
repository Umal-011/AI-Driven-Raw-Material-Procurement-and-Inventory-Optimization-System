"""
Module 4: Inventory Risk Monitoring
Monitors stock levels, flags risks, and calculates reorder urgency.
Status: ~60% — rule-based risk engine done. Predictive stockout ML model is TODO.
"""

import json
from datetime import datetime, timedelta


RISK_THRESHOLDS = {
    "critical_pct": 0.15,   # < 15% of max = Critical
    "low_pct":      0.30,   # < 30% of max = Low
    "excess_pct":   0.85,   # > 85% of max = Overstocked
}


def assess_inventory_risk(item: dict) -> dict:
    """
    Evaluate inventory risk for a single material.
    Returns enriched item dict with risk metadata.
    
    TODO: Integrate demand forecast to compute dynamic days-of-supply.
    TODO: Add supplier lead time into stockout probability model.
    """
    stock = item["current_stock"]
    capacity = item["max_capacity"]
    reorder = item["reorder_point"]
    pct = stock / capacity if capacity > 0 else 0

    if pct < RISK_THRESHOLDS["critical_pct"]:
        risk_level = "Critical"
        risk_color = "#ef4444"
        action = "URGENT: Place order immediately"
        urgency_score = 95
    elif stock < reorder:
        risk_level = "Low"
        risk_color = "#f97316"
        action = "Order this week — below reorder point"
        urgency_score = 70
    elif pct > RISK_THRESHOLDS["excess_pct"]:
        risk_level = "Overstocked"
        risk_color = "#8b5cf6"
        action = "Hold — review demand forecast before ordering"
        urgency_score = 5
    else:
        risk_level = "Adequate"
        risk_color = "#22c55e"
        action = "Monitor — no immediate action required"
        urgency_score = 20

    days_of_supply = item.get("days_of_supply", 0)
    stockout_alert = days_of_supply < 14

    return {
        **item,
        "stock_pct": round(pct * 100, 1),
        "risk_level": risk_level,
        "risk_color": risk_color,
        "recommended_action": action,
        "urgency_score": urgency_score,
        "stockout_alert": stockout_alert,
        "stockout_warning": f"⚠ Stockout risk in ~{days_of_supply} days" if stockout_alert else None,
    }


def compute_reorder_qty(item: dict, forecast_demand_monthly: float = None) -> int:
    """
    Compute Economic-style reorder quantity.
    Uses EOQ-like formula if demand is known, else uses capacity-based rule.
    
    TODO: Implement full EOQ with holding cost & ordering cost parameters.
    TODO: Safety stock calculation based on demand variability.
    """
    capacity = item["max_capacity"]
    current = item["current_stock"]
    
    if forecast_demand_monthly:
        # Simple: order 2 months of demand, adjusted for current stock
        target = forecast_demand_monthly * 2
        reorder_qty = max(0, int(target - current))
    else:
        # Default: fill to 75% capacity
        target = int(capacity * 0.75)
        reorder_qty = max(0, target - current)

    return reorder_qty


def run_inventory_analysis(data_path="data/procurement_data.json") -> list:
    """Full inventory risk assessment."""
    with open(data_path) as f:
        data = json.load(f)

    inventory = data["inventory"]
    results = [assess_inventory_risk(item) for item in inventory]
    results.sort(key=lambda x: x["urgency_score"], reverse=True)

    print("\n=== INVENTORY RISK REPORT ===")
    for item in results:
        alert = " 🚨 " + item["stockout_warning"] if item["stockout_alert"] else ""
        print(f"  {item['material']}: {item['risk_level']} | "
              f"{item['stock_pct']}% stocked | {item['days_of_supply']} days supply{alert}")
        print(f"    → {item['recommended_action']}")

    return results


if __name__ == "__main__":
    run_inventory_analysis()
