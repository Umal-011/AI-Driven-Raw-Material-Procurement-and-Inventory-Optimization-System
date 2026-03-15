"""
Module 5: Smart Procurement Recommendation Engine
Combines demand forecast + price signals + inventory risk + supplier scores
to generate actionable procurement recommendations.
Status: ~55% — rule-based engine complete. Optimization solver (LP/MIP) is TODO.
"""

import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from modules.demand_forecast import forecast_demand
from modules.price_prediction import predict_prices
from modules.supplier_scoring import rank_suppliers_by_material, score_supplier
from modules.inventory_risk import assess_inventory_risk, compute_reorder_qty


def generate_recommendations(data_path="data/procurement_data.json") -> list:
    """
    Core recommendation engine.
    
    For each material:
      1. Check inventory risk level
      2. Check price signal (buy now vs wait)
      3. Check demand forecast trend
      4. Select best supplier
      5. Compute recommended order quantity
      6. Generate final action recommendation
    
    TODO: Replace rule engine with Linear Programming / MILP optimizer.
    TODO: Add budget constraint handling.
    TODO: Multi-supplier split order optimization.
    """
    with open(data_path) as f:
        data = json.load(f)

    # Pre-compute all signals
    ranked_suppliers = rank_suppliers_by_material(data["suppliers"])
    recommendations = []

    for material in data["materials"]:
        # --- Inventory Signal ---
        inv_item = next((i for i in data["inventory"] if i["material"] == material), None)
        inv_risk = assess_inventory_risk(inv_item) if inv_item else {}

        # --- Demand Signal ---
        demand_vals = [d["demand"] for d in data["demand_history"].get(material, [])]
        demand_result = forecast_demand(demand_vals, periods_ahead=3) if demand_vals else {}
        avg_forecast_demand = (
            sum(demand_result.get("forecasts", [0])) / 3 if demand_result.get("forecasts") else 0
        )

        # --- Price Signal ---
        price_vals = [p["price"] for p in data["price_history"].get(material, [])]
        price_result = predict_prices(price_vals) if price_vals else {}
        price_signal = price_result.get("price_signal", "NEUTRAL")
        current_price = price_result.get("current_price", 0)

        # --- Supplier Signal ---
        top_suppliers = ranked_suppliers.get(material, [])
        best_supplier = top_suppliers[0] if top_suppliers else None

        # --- Decision Logic ---
        urgency = inv_risk.get("urgency_score", 0)
        demand_trend = demand_result.get("trend", "Stable")
        inv_level = inv_risk.get("risk_level", "Adequate")

        # Composite decision
        if urgency >= 85 or inv_level == "Critical":
            action = "ORDER IMMEDIATELY"
            priority = "Critical"
            timing = "Today / This Week"
        elif urgency >= 60 or inv_level == "Low":
            if price_signal == "WAIT":
                action = "ORDER SOON — Monitor price for 2–3 days"
                timing = "This Week"
            else:
                action = "PLACE ORDER"
                timing = "This Week"
            priority = "High"
        elif price_signal == "BUY NOW" and demand_trend == "Increasing":
            action = "OPPORTUNISTIC BUY — Favourable price window"
            priority = "Medium"
            timing = "Next 2 Weeks"
        elif price_signal == "WAIT" and inv_level == "Adequate":
            action = "HOLD — Wait for better price"
            priority = "Low"
            timing = "Within Month"
        else:
            action = "MONITOR — No urgent action needed"
            priority = "Low"
            timing = "Within Month"

        # Reorder quantity
        reorder_qty = compute_reorder_qty(inv_item, avg_forecast_demand) if inv_item else 0

        recommendations.append({
            "material": material,
            "action": action,
            "priority": priority,
            "timing": timing,
            "recommended_qty": reorder_qty,
            "recommended_supplier": best_supplier["name"] if best_supplier else "N/A",
            "supplier_score": best_supplier["composite_score"] if best_supplier else 0,
            "current_price": current_price,
            "price_signal": price_signal,
            "price_trend_pct": price_result.get("pct_change_expected", 0),
            "demand_trend": demand_trend,
            "inventory_level": inv_level,
            "urgency_score": urgency,
            "days_of_supply": inv_item.get("days_of_supply", 0) if inv_item else 0,
            "reason": f"Inventory: {inv_level} | Price: {price_signal} | Demand: {demand_trend}",
        })

    # Sort by urgency
    recommendations.sort(key=lambda x: x["urgency_score"], reverse=True)
    return recommendations


def print_report(recs: list):
    print("\n" + "=" * 60)
    print("  SMART PROCUREMENT RECOMMENDATIONS")
    print("=" * 60)
    for r in recs:
        print(f"\n📦 {r['material']}")
        print(f"   Action  : {r['action']}")
        print(f"   Priority: {r['priority']} | Timing: {r['timing']}")
        print(f"   Qty     : {r['recommended_qty']} kg → Supplier: {r['recommended_supplier']}")
        print(f"   Signals : {r['reason']}")


if __name__ == "__main__":
    recs = generate_recommendations()
    print_report(recs)
