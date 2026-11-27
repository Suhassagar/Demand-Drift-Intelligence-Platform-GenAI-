from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import SessionLocal
from models import InvestigationEvent, Product, Store, InvestigationTimeline

app = FastAPI(title="DDIP API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Existing dashboard endpoint
@app.get("/api/events")
def get_events(db: Session = Depends(get_db)):
    events = db.query(InvestigationEvent).order_by(InvestigationEvent.detected_time.desc()).all()
    result = []
    for event in events:
        product = db.query(Product).filter_by(product_id=event.product_id).first()
        store = db.query(Store).filter_by(store_id=event.store_id).first()
        
        reasoning = event.reasoning_summary or ""
        primary_cause = reasoning.split('). ')[0] + ')' if '). ' in reasoning else reasoning
        
        result.append({
            "id": event.event_id,
            "product": product.product_name,
            "store": store.store_name,
            "detected_time": event.detected_time,
            "drift_score": event.drift_score,
            "status": event.status,
            "primary_cause": primary_cause,
            "full_summary": reasoning,
            "recommended_action": event.recommended_action
        })
    return result

# New Feature 1 Endpoint: List Investigations
@app.get("/api/investigations")
def get_investigations(db: Session = Depends(get_db)):
    events = db.query(InvestigationEvent).order_by(InvestigationEvent.detected_time.desc()).all()
    result = []
    for event in events:
        product = db.query(Product).filter_by(product_id=event.product_id).first()
        store = db.query(Store).filter_by(store_id=event.store_id).first()
        result.append({
            "id": event.event_id,
            "product": product.product_name,
            "store": store.store_name,
            "detected_time": event.detected_time,
            "drift_score": event.drift_score,
            "severity": event.severity,
            "status": event.status
        })
    return result

# New Feature 1 Endpoint: Investigation Details
@app.get("/api/investigations/{id}")
def get_investigation_details(id: int, db: Session = Depends(get_db)):
    event = db.query(InvestigationEvent).filter(InvestigationEvent.event_id == id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Investigation not found")
        
    product = db.query(Product).filter_by(product_id=event.product_id).first()
    store = db.query(Store).filter_by(store_id=event.store_id).first()
    timeline = db.query(InvestigationTimeline).filter(InvestigationTimeline.event_id == id).order_by(InvestigationTimeline.timestamp).all()
    from models import RecommendationScenario
    scenarios = db.query(RecommendationScenario).filter(RecommendationScenario.event_id == id).all()
    
    return {
        "id": event.event_id,
        "product": product.product_name,
        "store": store.store_name,
        "detected_time": event.detected_time,
        "drift_score": event.drift_score,
        "severity": event.severity,
        "status": event.status,
        "reasoning_summary": event.reasoning_summary,
        "recommended_action": event.recommended_action,
        "evidence_breakdown": event.evidence_breakdown,
        "timeline": [
            {"timestamp": tl.timestamp, "description": tl.description} for tl in timeline
        ],
        "scenarios": [
            {
                "id": s.scenario_id,
                "type": s.scenario_type,
                "description": s.description,
                "recovery_pct": s.projected_recovery_pct,
                "revenue_gain": s.projected_revenue_gain
            } for s in scenarios
        ]
    }

@app.post("/api/investigations/{id}/simulate")
def simulate_investigation(id: int, db: Session = Depends(get_db)):
    from models import RecommendationScenario
    from services.agents import SimulationAgent
    event = db.query(InvestigationEvent).filter(InvestigationEvent.event_id == id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Investigation not found")
        
    existing = db.query(RecommendationScenario).filter(RecommendationScenario.event_id == id).all()
    if existing:
        return {"message": "Scenarios already generated", "count": len(existing)}
        
    product = db.query(Product).filter_by(product_id=event.product_id).first()
    store = db.query(Store).filter_by(store_id=event.store_id).first()
    
    SimulationAgent(db, event, product, store)
    return {"message": "Simulated 3 recovery scenarios successfully."}

from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str

@app.get("/api/revenue-impact")
def get_revenue_impact(db: Session = Depends(get_db)):
    events = db.query(InvestigationEvent).all()
    
    total_risk = 0
    products_impacted = set()
    regions_impacted = set()
    threats = []
    
    for event in events:
        product = db.query(Product).filter_by(product_id=event.product_id).first()
        store = db.query(Store).filter_by(store_id=event.store_id).first()
        
        # Formula: Expected Demand Loss × Product Price × Forecast Window
        demand_loss = event.drift_score * 120 
        revenue_at_risk = demand_loss * product.base_price * 7
        
        total_risk += revenue_at_risk
        products_impacted.add(product.product_name)
        regions_impacted.add(store.region)
        
        if revenue_at_risk > 50000:
            category = "Critical"
        elif revenue_at_risk > 25000:
            category = "High Risk"
        elif revenue_at_risk > 5000:
            category = "Medium Risk"
        else:
            category = "Low Risk"
            
        threats.append({
            "id": event.event_id,
            "product_id": product.product_id,
            "product": product.product_name,
            "store": store.store_name,
            "region": store.region,
            "demand_loss": round(demand_loss),
            "revenue_at_risk": round(revenue_at_risk, 2),
            "risk_category": category,
            "drift_score": event.drift_score,
            "detected_time": event.detected_time
        })
        
    threats.sort(key=lambda x: x["revenue_at_risk"], reverse=True)
    
    return {
        "total_revenue_at_risk": round(total_risk, 2),
        "products_impacted_count": len(products_impacted),
        "regions_impacted_count": len(regions_impacted),
        "top_threats": threats[:10]
    }

import os
from google import genai

@app.post("/api/chat")
def chat_with_copilot(req: ChatRequest, db: Session = Depends(get_db)):
    impact_data = get_revenue_impact(db)
    threats = impact_data["top_threats"]
    
    from services.forecaster import ForecastEngine
    
    context = f"Total Revenue At Risk: ${impact_data['total_revenue_at_risk']}\nCURRENT BUSINESS THREATS:\n"
    for idx, t in enumerate(threats):
        context += f"- {t['product']} at {t['store']} ({t['region']}): {t['risk_category']}, Current Revenue At Risk: ${t['revenue_at_risk']}\n"
        
        # Only inject Forecast logic for the top 5 most critical threats
        if idx < 5 and "product_id" in t:
            engine = ForecastEngine(db, t["product_id"])
            forecast_data = engine.generate_forecast()
            if forecast_data:
                for f in forecast_data["forecasts"]:
                    context += f"   * [FORECAST] {f['window_days']} Days Out -> Projected Demand: {f['projected_demand']}, Projected Revenue: ${f['projected_revenue']}, Revenue Risk: ${f['revenue_at_risk']} (Confidence: {f['confidence_score']})\n"
    
    prompt = f"""
You are DDIP Copilot, an AI Enterprise Decision Intelligence assistant. 
You are speaking to an executive. Keep answers concise, data-driven, and highly actionable.
Crucially, you now have access to multi-window future FORECASTS for critical threats.
When asked about the future or long-term risk, you MUST analyze the projected demands and revenue risks to give strategic advice.

Use the following context from our live database and forecast engine:
{context}

User Question: {req.message}
"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"response": f"[MOCK AI] I see you are asking about '{req.message}'. Based on my context, we have ${threats[0]['revenue_at_risk']} at risk for {threats[0]['product']}. Set GEMINI_API_KEY for real responses."}
        
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=prompt
    )
    return {"response": response.text}

from apscheduler.schedulers.background import BackgroundScheduler
from services.pipeline import run_autonomous_monitoring
from models import AlertEvent

scheduler = BackgroundScheduler()

@app.on_event("startup")
def start_scheduler():
    scheduler.add_job(run_autonomous_monitoring, 'cron', hour=2, minute=0)
    scheduler.start()
    print("APScheduler started: Nightly monitoring scheduled at 2:00 AM.")

@app.on_event("shutdown")
def stop_scheduler():
    scheduler.shutdown()

@app.post("/api/trigger-monitoring")
def trigger_monitoring():
    run_id = run_autonomous_monitoring()
    if run_id:
        return {"message": "Autonomous monitoring pipeline completed.", "run_id": run_id}
    raise HTTPException(status_code=500, detail="Pipeline failed.")

@app.get("/api/alerts")
def get_alerts(db: Session = Depends(get_db)):
    alerts = db.query(AlertEvent).order_by(AlertEvent.created_at.desc()).all()
    return [{
        "id": a.alert_id,
        "event_id": a.event_id,
        "severity": a.severity,
        "message": a.message,
        "created_at": a.created_at,
        "is_read": a.is_read
    } for a in alerts]

@app.post("/api/alerts/{id}/read")
def mark_alert_read(id: int, db: Session = Depends(get_db)):
    alert = db.query(AlertEvent).filter(AlertEvent.alert_id == id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_read = True
    db.commit()
    return {"message": "Alert marked as read."}

from models import NotificationLog

@app.get("/api/notifications")
def get_notifications(db: Session = Depends(get_db)):
    logs = db.query(NotificationLog).order_by(NotificationLog.sent_at.desc()).all()
    return [{
        "id": l.id,
        "alert_id": l.alert_id,
        "channel": l.channel,
        "status": l.status,
        "sent_at": l.sent_at
    } for l in logs]

@app.get("/api/alerts/{id}/notifications")
def get_alert_notifications(id: int, db: Session = Depends(get_db)):
    logs = db.query(NotificationLog).filter(NotificationLog.alert_id == id).order_by(NotificationLog.sent_at.desc()).all()
    return [{
        "id": l.id,
        "channel": l.channel,
        "status": l.status,
        "sent_at": l.sent_at
    } for l in logs]

from services.ml_forecaster import RealMLForecaster

@app.get("/api/forecast/{product_id}")
def get_product_forecast(product_id: int, db: Session = Depends(get_db)):
    engine = RealMLForecaster(db, product_id)
    forecast = engine.predict_future()
    if not forecast:
        raise HTTPException(status_code=404, detail="Product not found")
    if "error" in forecast:
        raise HTTPException(status_code=400, detail=forecast["error"])
    return forecast

@app.get("/api/dashboard/ceo")
def get_ceo_dashboard(db: Session = Depends(get_db)):
    impact_data = get_revenue_impact(db)
    top_threats = impact_data["top_threats"][:3]
    return {
        "total_revenue_at_risk": impact_data["total_revenue_at_risk"],
        "forecasted_revenue_loss_90d": impact_data["total_revenue_at_risk"] * 3.5, # Simulated 90-day extrapolation
        "critical_threats": top_threats
    }

@app.get("/api/dashboard/coo")
def get_coo_dashboard(db: Session = Depends(get_db)):
    # Simulate inventory issues
    inventory_issues = db.query(Inventory).filter(Inventory.stock < 100).limit(5).all()
    issues = []
    for inv in inventory_issues:
        prod = db.query(Product).filter(Product.product_id == inv.product_id).first()
        store = db.query(Store).filter(Store.store_id == inv.store_id).first()
        issues.append({
            "product": prod.product_name if prod else "Unknown",
            "store": store.store_name if store else "Unknown",
            "region": store.region if store else "Unknown",
            "stock": inv.stock
        })
    return {
        "inventory_shortages": issues,
        "supply_chain_risk_score": 82, # Simulated high risk out of 100
        "delayed_shipments": len(issues) * 2
    }

@app.get("/api/dashboard/marketing")
def get_marketing_dashboard(db: Session = Depends(get_db)):
    # Simulate active promotions and their ROI
    return {
        "active_campaigns": 3,
        "campaign_roi": "+14.2%",
        "top_performing_promo": "Summer Sale (West Coast)",
        "promotions_at_risk": 1 # Promotion active but sales are dropping
    }

from pydantic import BaseModel
from services.simulator import DigitalTwinSimulator

class SimulationRequest(BaseModel):
    product_id: int
    scenario_type: str # "PRICE_REDUCTION" or "INVENTORY_TRANSFER"
    parameters: dict

@app.post("/api/simulate")
def run_simulation(req: SimulationRequest, db: Session = Depends(get_db)):
    simulator = DigitalTwinSimulator(db, req.product_id)
    
    if req.scenario_type == "PRICE_REDUCTION":
        discount = req.parameters.get("discount_pct", 10.0)
        current_demand = req.parameters.get("current_demand", 100)
        result = simulator.simulate_price_reduction(discount, current_demand)
        
    elif req.scenario_type == "INVENTORY_TRANSFER":
        units = req.parameters.get("units_to_transfer", 50)
        cost = req.parameters.get("logistics_cost_per_unit", 2.50)
        result = simulator.simulate_inventory_transfer(units, cost)
        
    else:
        raise HTTPException(status_code=400, detail="Unknown scenario type")
        
    if not result:
        raise HTTPException(status_code=404, detail="Product not found for simulation")
        
    return result

class MLTrainRequest(BaseModel):
    product_id: int

@app.post("/api/ml/train")
def train_ml_model(req: MLTrainRequest, db: Session = Depends(get_db)):
    from services.ml_forecaster import RealMLForecaster
    engine = RealMLForecaster(db, req.product_id)
    result = engine.train_model()
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
        
    return result

@app.post("/api/war-room/{threat_id}")
def trigger_war_room(threat_id: int, db: Session = Depends(get_db)):
    from services.agent_swarm import SwarmOrchestrator
    orchestrator = SwarmOrchestrator(db, threat_id)
    result = orchestrator.run_war_room()
    
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
        
    return result
