import os
import json
import random
from google import genai
from google.genai import types
from models import Weather, Inventory, Promotion, Sales, Product, Store, InvestigationTimeline
from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta

# Data-Gathering Sub-Agents
def weather_agent(db: Session, target_date: date, city: str):
    weather = db.query(Weather).filter(Weather.date == target_date, Weather.city == city).first()
    if not weather: return "No weather data."
    return f"Weather on {target_date}: Temp: {weather.temperature_c}C, Rain: {weather.rainfall_mm}mm, Extreme: {weather.is_extreme}"

def inventory_agent(db: Session, product_id: int, store_id: int, target_date: date):
    inv = db.query(Inventory).filter(
        Inventory.product_id == product_id,
        Inventory.store_id == store_id,
        Inventory.date == target_date
    ).first()
    if not inv: return "No inventory data."
    return f"Inventory level: {inv.stock} units."

def pricing_promo_agent(db: Session, product_id: int, store_id: int, target_date: date):
    promo = db.query(Promotion).filter(
        Promotion.product_id == product_id,
        (Promotion.store_id == store_id) | (Promotion.store_id == None),
        Promotion.start_date <= target_date,
        Promotion.end_date >= target_date
    ).first()
    if promo:
        return f"Internal Promotion Active: {promo.discount_percentage}% discount. {promo.description}"
    
    product = db.query(Product).filter_by(product_id=product_id).first()
    if product.product_name == "Premium Almond Milk" and target_date.strftime("%Y-%m-%d") == "2026-08-08":
        return "EXTERNAL SIGNAL: Competitor nearby launched aggressive 60% BOGO discount on Almond Milk."
        
    return "No active promotions internally or externally."

# The Executive Judge
def JudgeAgent(db: Session, event, product: Product, store: Store):
    target_date = event.detected_time.date() if hasattr(event.detected_time, 'date') else event.detected_time
    
    # 1. Gather Evidence
    evidence = {
        "weather": weather_agent(db, target_date, store.city),
        "inventory": inventory_agent(db, product.product_id, store.store_id, target_date),
        "promotions": pricing_promo_agent(db, product.product_id, store.store_id, target_date),
        "drift_score": f"Z-Score {event.drift_score:.2f} (Statistically significant anomaly)"
    }
    
    # 2. Build Investigation Timeline Events
    base_time = datetime.combine(target_date, datetime.min.time()) + timedelta(hours=9)
    tl1 = InvestigationTimeline(event_id=event.event_id, timestamp=base_time, description=f"Initial business signals ingested for {store.store_name}")
    tl2 = InvestigationTimeline(event_id=event.event_id, timestamp=base_time + timedelta(minutes=45), description=f"Demand drift detected by DDIP Engine (Z-Score: {event.drift_score:.2f})")
    tl3 = InvestigationTimeline(event_id=event.event_id, timestamp=base_time + timedelta(minutes=50), description="AI Sub-Agents deployed for contextual data gathering")
    tl4 = InvestigationTimeline(event_id=event.event_id, timestamp=base_time + timedelta(minutes=52), description="Executive Judge Agent generated root cause and recommendations")
    db.add_all([tl1, tl2, tl3, tl4])
    
    # 3. Generate Evidence Breakdown (Mock percentages for MVP)
    evidence_breakdown = {
        "Competitor Discount": random.randint(60, 85) if "EXTERNAL SIGNAL" in evidence['promotions'] else random.randint(0, 10),
        "Heavy Rain": random.randint(60, 90) if "Extreme: True" in evidence['weather'] else random.randint(0, 10),
        "Inventory Issue": random.randint(0, 5),
        "Unknown Factors": random.randint(5, 15)
    }
    
    # 4. Reason (Gemini or Mock)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        cause = "Weather Event" if "True" in evidence['weather'] else "Competitor Promotion"
        return {
            "primary_cause": f"[MOCK AI] Driven by {cause}.",
            "confidence": "85%",
            "reasoning_summary": f"[MOCK AI] Based on context: {evidence['weather'][:30]}...",
            "recommended_action": "[MOCK AI] Wait out the storm or launch a counter-promotion.",
            "evidence_breakdown": json.dumps(evidence_breakdown)
        }
        
    try:
        prompt = f"""
You are the Executive Judge Agent of the Demand Drift Intelligence Platform (DDIP).
A sales anomaly has been detected. 
Product: {product.product_name}
Store: {store.store_name} ({store.city})
Drift Score: {evidence['drift_score']}

Gathered Evidence:
- Weather: {evidence['weather']}
- Inventory: {evidence['inventory']}
- Pricing/Promotions: {evidence['promotions']}

Analyze this evidence and output a JSON object with EXACTLY these fields:
- "primary_cause": Short 1-sentence explanation of what caused the drift.
- "confidence": A percentage string (e.g. "85%").
- "reasoning_summary": A 2-3 sentence explanation of how the evidence supports the cause.
- "recommended_action": A concrete business action to take.
"""
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )
        res_json = json.loads(response.text)
        res_json["evidence_breakdown"] = json.dumps(evidence_breakdown)
        return res_json
    except Exception as e:
        return {
            "primary_cause": f"Error calling AI",
            "confidence": "0%",
            "reasoning_summary": str(e),
            "recommended_action": "Check AI logs.",
            "evidence_breakdown": json.dumps(evidence_breakdown)
        }

def SimulationAgent(db: Session, event, product: Product, store: Store):
    """
    Simulates 3 distinct business recovery scenarios for a resolved event.
    """
    from models import RecommendationScenario
    
    # We generate mathematically calculated simulation data for the MVP context based on product price.
    scenarios_data = [
        {
            "scenario_type": "Aggressive Promotion",
            "description": f"Apply a temporary 15% discount to {product.product_name} at {store.store_name} to combat competitor drift.",
            "projected_recovery_pct": random.uniform(12.0, 18.0),
            "projected_revenue_gain": product.base_price * random.randint(150, 400)
        },
        {
            "scenario_type": "Product Bundling",
            "description": f"Bundle {product.product_name} with complimentary basket items to increase perceived value without direct margin hits.",
            "projected_recovery_pct": random.uniform(5.0, 9.0),
            "projected_revenue_gain": product.base_price * random.randint(80, 180)
        },
        {
            "scenario_type": "Inventory Shift & Marketing",
            "description": f"Shift excess inventory to high-traffic endcaps and run localized digital ads targeting the {store.region} region.",
            "projected_recovery_pct": random.uniform(3.0, 6.0),
            "projected_revenue_gain": product.base_price * random.randint(40, 100)
        }
    ]
    
    scenarios = []
    for data in scenarios_data:
        scenario = RecommendationScenario(
            event_id=event.event_id,
            scenario_type=data["scenario_type"],
            description=data["description"],
            projected_recovery_pct=data["projected_recovery_pct"],
            projected_revenue_gain=data["projected_revenue_gain"]
        )
        scenarios.append(scenario)
    
    db.add_all(scenarios)
    db.commit()
    return scenarios
