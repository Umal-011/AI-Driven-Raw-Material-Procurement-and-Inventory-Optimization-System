"""
╔══════════════════════════════════════════════════════════════╗
║     AI-Driven Raw Material Procurement Optimization System   ║
║                      v0.6 — Demo Build                       ║
╚══════════════════════════════════════════════════════════════╝

PROJECT STATUS: ~60% Complete
  ✅ Data simulation engine
  ✅ Demand forecasting (linear trend + seasonal)
  ✅ Price prediction (EMA + trend signals)
  ✅ Supplier scoring (KPI-weighted)
  ✅ Inventory risk monitoring
  ✅ Rule-based recommendation engine
  ✅ Full interactive dashboard (HTML/JS)
  ⬡ TODO: ML models (LSTM, ARIMA, XGBoost)
  ⬡ TODO: LP/MILP procurement optimizer
  ⬡ TODO: Real data connectors (ERP, SAP)
  ⬡ TODO: User auth, order placement API

HOW TO RUN:
  1. Generate data:    python data/generate_data.py
  2. Run all modules:  python main.py
  3. Open dashboard:   open dashboard.html  (in any browser)

PROJECT STRUCTURE:
  procurement_system/
  ├── main.py                        ← Entry point
  ├── dashboard.html                 ← Full interactive UI
  ├── data/
  │   ├── generate_data.py           ← Simulated dataset generator
  │   └── procurement_data.json      ← Generated dataset
  └── modules/
      ├── demand_forecast.py         ← Module 1: Demand Forecasting
      ├── price_prediction.py        ← Module 2: Price Prediction
      ├── supplier_scoring.py        ← Module 3: Supplier Evaluation
      ├── inventory_risk.py          ← Module 4: Inventory Risk
      └── recommendation_engine.py  ← Module 5: Procurement Decisions
"""

import json
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

def main():
    print("=" * 60)
    print("  AI Procurement Optimization System — v0.6")
    print("=" * 60)

    # Step 1: Ensure data exists
    data_path = "data/procurement_data.json"
    if not os.path.exists(data_path):
        print("\n[1/5] Generating simulation dataset...")
        from data.generate_data import build_full_dataset
        data = build_full_dataset()
        os.makedirs("data", exist_ok=True)
        with open(data_path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"      ✓ {len(data['materials'])} materials, {len(data['suppliers'])} suppliers")
    else:
        print(f"\n[1/5] Dataset found: {data_path}")

    # Step 2: Demand Forecasting
    print("\n[2/5] Running demand forecasting...")
    from modules.demand_forecast import run_all_forecasts
    demand_results = run_all_forecasts(data_path)
    print(f"      ✓ Forecasted {len(demand_results)} materials (6 months ahead)")

    # Step 3: Price Prediction
    print("\n[3/5] Running price predictions...")
    from modules.price_prediction import run_all_price_predictions
    price_results = run_all_price_predictions(data_path)
    buy_signals = sum(1 for r in price_results.values() if r["price_signal"] == "BUY NOW")
    wait_signals = sum(1 for r in price_results.values() if r["price_signal"] == "WAIT")
    print(f"      ✓ {buy_signals} BUY NOW signals, {wait_signals} WAIT signals")

    # Step 4: Supplier Evaluation
    print("\n[4/5] Evaluating supplier performance...")
    from modules.supplier_scoring import generate_supplier_report
    ranked = generate_supplier_report(data_path)
    total_sups = sum(len(v) for v in ranked.values())
    print(f"      ✓ {total_sups} suppliers scored and ranked")

    # Step 5: Inventory + Recommendations
    print("\n[5/5] Generating procurement recommendations...")
    from modules.recommendation_engine import generate_recommendations, print_report
    recs = generate_recommendations(data_path)
    print_report(recs)

    urgent = [r for r in recs if r["priority"] in ("Critical", "High")]
    print(f"\n✅ Done. {len(urgent)} urgent procurement actions identified.")
    print("\n📊 Open dashboard.html in your browser to view the full UI.")
    print("=" * 60)


if __name__ == "__main__":
    main()
