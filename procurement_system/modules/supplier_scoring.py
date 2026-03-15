"""
Module 3: Supplier Performance Scoring & Evaluation
Computes weighted KPI scores and ranks suppliers per material.
Status: ~65% — scoring logic complete. ML clustering and risk prediction are TODO.
"""

import json


WEIGHTS = {
    "on_time_delivery":      0.35,
    "quality_score":         0.30,
    "price_competitiveness": 0.20,
    "responsiveness":        0.15,
}


def score_supplier(supplier: dict) -> dict:
    """
    Calculate weighted performance score for a single supplier.
    Score range: 0–100.
    """
    score = sum(
        supplier.get(kpi, 0) * weight
        for kpi, weight in WEIGHTS.items()
    )
    score = round(score, 2)
    if score >= 90:
        grade, badge = "A+", "Preferred"
    elif score >= 85:
        grade, badge = "A", "Approved"
    elif score >= 78:
        grade, badge = "B", "Conditional"
    else:
        grade, badge = "C", "Review Required"

    risk_flags = []
    if supplier.get("on_time_delivery", 100) < 80:
        risk_flags.append("High delivery delay risk")
    if supplier.get("quality_score", 100) < 80:
        risk_flags.append("Quality issues reported")
    if supplier.get("lead_time_days", 0) > 20:
        risk_flags.append("Long lead time — plan ahead")
    if supplier.get("price_competitiveness", 100) < 78:
        risk_flags.append("Above-market pricing")

    return {
        **supplier,
        "composite_score": score,
        "grade": grade,
        "badge": badge,
        "risk_flags": risk_flags,
        "risk_level": "High" if len(risk_flags) >= 2 else "Medium" if risk_flags else "Low",
    }


def rank_suppliers_by_material(suppliers: list) -> dict:
    """
    Group and rank suppliers by material.
    Returns dict: material -> ranked list of scored suppliers.
    
    TODO: Add ML clustering to segment supplier tiers automatically.
    TODO: Add geopolitical / ESG risk scoring layer.
    """
    scored = [score_supplier(s) for s in suppliers]
    by_material = {}
    for s in scored:
        mat = s["material"]
        if mat not in by_material:
            by_material[mat] = []
        by_material[mat].append(s)

    # Sort each group by composite score descending
    for mat in by_material:
        by_material[mat].sort(key=lambda x: x["composite_score"], reverse=True)
        for rank, s in enumerate(by_material[mat], 1):
            s["rank"] = rank

    return by_material


def get_best_supplier(material: str, ranked: dict) -> dict | None:
    """Return the top-ranked supplier for a given material."""
    suppliers = ranked.get(material, [])
    return suppliers[0] if suppliers else None


def generate_supplier_report(data_path="data/procurement_data.json") -> dict:
    """Full supplier evaluation report."""
    with open(data_path) as f:
        data = json.load(f)

    ranked = rank_suppliers_by_material(data["suppliers"])

    print("\n=== SUPPLIER PERFORMANCE REPORT ===")
    for material, suppliers in ranked.items():
        print(f"\n{material}:")
        for s in suppliers:
            flags = f" ⚠ {', '.join(s['risk_flags'])}" if s['risk_flags'] else ""
            print(f"  #{s['rank']} {s['name']} | Score: {s['composite_score']} | "
                  f"Grade: {s['grade']} | {s['badge']}{flags}")

    return ranked


if __name__ == "__main__":
    generate_supplier_report()
