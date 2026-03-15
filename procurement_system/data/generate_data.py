"""
Simulated dataset generator for Procurement Optimization System
Generates realistic supply chain data for demo/testing purposes
"""

import json
import random
import math
from datetime import datetime, timedelta

random.seed(42)

MATERIALS = ["Steel Coils", "Aluminum Sheets", "Copper Wire", "Plastic Pellets", "Carbon Fiber", "Silicon Wafers"]
SUPPLIERS = {
    "Steel Coils":     ["SteelMart Inc", "MetalPro Ltd", "AlloySource Co"],
    "Aluminum Sheets": ["AluminumFirst", "LightMetal Corp", "AlloySource Co"],
    "Copper Wire":     ["CopperKing", "WireWorks Ltd", "ElectraMat"],
    "Plastic Pellets": ["PolyBase Inc", "PlastiCore", "ChemSupply"],
    "Carbon Fiber":    ["FiberTech", "CompositesPro", "AeroMat"],
    "Silicon Wafers":  ["SiliconEdge", "WaferTech", "MicroMat"],
}

BASE_PRICES = {
    "Steel Coils": 820,
    "Aluminum Sheets": 2400,
    "Copper Wire": 8500,
    "Plastic Pellets": 1200,
    "Carbon Fiber": 22000,
    "Silicon Wafers": 15000,
}

def generate_price_history(material, months=18):
    """Generate simulated monthly price history with trends and seasonality."""
    base = BASE_PRICES[material]
    prices = []
    today = datetime.today()
    for i in range(months, 0, -1):
        date = today - timedelta(days=30 * i)
        trend = 1 + 0.003 * (months - i)
        season = 1 + 0.05 * math.sin(2 * math.pi * date.month / 12)
        noise = random.uniform(0.96, 1.04)
        price = round(base * trend * season * noise, 2)
        prices.append({"date": date.strftime("%Y-%m"), "price": price})
    return prices

def generate_demand_history(material, months=18):
    """Generate simulated monthly demand/consumption history."""
    base_demand = random.randint(400, 1200)
    demands = []
    today = datetime.today()
    for i in range(months, 0, -1):
        date = today - timedelta(days=30 * i)
        trend = 1 + 0.005 * (months - i)
        season = 1 + 0.12 * math.sin(2 * math.pi * (date.month - 3) / 12)
        noise = random.uniform(0.88, 1.12)
        demand = max(50, int(base_demand * trend * season * noise))
        demands.append({"date": date.strftime("%Y-%m"), "demand": demand})
    return demands

def generate_supplier_data():
    """Generate supplier performance scores and metadata."""
    suppliers = []
    for material, sup_list in SUPPLIERS.items():
        for sup in sup_list:
            on_time = round(random.uniform(72, 98), 1)
            quality = round(random.uniform(78, 99), 1)
            price_comp = round(random.uniform(75, 96), 1)
            resp = round(random.uniform(70, 97), 1)
            score = round((on_time * 0.35 + quality * 0.30 + price_comp * 0.20 + resp * 0.15), 1)
            suppliers.append({
                "name": sup,
                "material": material,
                "on_time_delivery": on_time,
                "quality_score": quality,
                "price_competitiveness": price_comp,
                "responsiveness": resp,
                "overall_score": score,
                "lead_time_days": random.randint(5, 25),
                "min_order_qty": random.choice([100, 200, 500, 1000]),
                "reliability": "High" if score > 88 else "Medium" if score > 78 else "Low"
            })
    return suppliers

def generate_inventory_data():
    """Generate current inventory snapshot."""
    inventory = []
    for material in MATERIALS:
        max_stock = random.randint(2000, 8000)
        current = random.randint(int(max_stock * 0.08), int(max_stock * 0.85))
        reorder_point = int(max_stock * 0.25)
        status = "Critical" if current < reorder_point * 0.5 else \
                 "Low" if current < reorder_point else \
                 "Adequate" if current < max_stock * 0.7 else "Overstocked"
        inventory.append({
            "material": material,
            "current_stock": current,
            "max_capacity": max_stock,
            "reorder_point": reorder_point,
            "unit": "kg",
            "status": status,
            "days_of_supply": random.randint(8, 65),
            "last_updated": datetime.today().strftime("%Y-%m-%d")
        })
    return inventory

def generate_procurement_recommendations():
    """Generate smart procurement recommendations."""
    recs = []
    for material in MATERIALS:
        suppliers = SUPPLIERS[material]
        best_supplier = random.choice(suppliers)
        urgency = random.choice(["High", "Medium", "Low"])
        recs.append({
            "material": material,
            "recommended_supplier": best_supplier,
            "recommended_qty": random.randint(500, 3000),
            "recommended_buy_window": random.choice(["This Week", "Next Week", "Within 2 Weeks", "Within Month"]),
            "urgency": urgency,
            "expected_price": round(BASE_PRICES[material] * random.uniform(0.95, 1.05), 2),
            "price_trend": random.choice(["Rising", "Stable", "Falling"]),
            "reason": random.choice([
                "Inventory below reorder point",
                "Price expected to rise 8% next month",
                "Supplier lead time risk detected",
                "Demand forecast spike in 3 weeks",
                "Price dip window — optimal buying opportunity"
            ])
        })
    return recs

def build_full_dataset():
    dataset = {
        "generated_at": datetime.today().isoformat(),
        "materials": MATERIALS,
        "price_history": {m: generate_price_history(m) for m in MATERIALS},
        "demand_history": {m: generate_demand_history(m) for m in MATERIALS},
        "suppliers": generate_supplier_data(),
        "inventory": generate_inventory_data(),
        "recommendations": generate_procurement_recommendations(),
    }
    return dataset

if __name__ == "__main__":
    data = build_full_dataset()
    with open("data/procurement_data.json", "w") as f:
        json.dump(data, f, indent=2)
    print("Dataset generated: data/procurement_data.json")
    print(f"  Materials: {len(data['materials'])}")
    print(f"  Suppliers: {len(data['suppliers'])}")
    print(f"  Inventory items: {len(data['inventory'])}")
