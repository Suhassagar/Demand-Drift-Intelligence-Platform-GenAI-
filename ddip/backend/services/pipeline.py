import time
from datetime import datetime
from sqlalchemy.orm import Session
from database import SessionLocal
from models import MonitoringRun, AlertEvent, InvestigationEvent, Product, Store, RecommendationScenario

def run_autonomous_monitoring():
    db = SessionLocal()
    start_time = time.time()
    
    run = MonitoringRun(status="Running")
    db.add(run)
    db.commit()
    
    from services.notifications import dispatch_notifications
    try:
        # Fetch unresolved events
        open_events = db.query(InvestigationEvent).filter(InvestigationEvent.status == "Open").all()
        anomalies_detected = len(open_events)
        alerts_generated = 0
        
        for event in open_events:
            product = db.query(Product).filter_by(product_id=event.product_id).first()
            store = db.query(Store).filter_by(store_id=event.store_id).first()
            
            # 1. Judge Analysis
            event.reasoning_summary = f"[AUTO AI] Anomalous drift of {event.drift_score:.2f} detected for {product.product_name}."
            event.recommended_action = "[AUTO AI] Launch immediate automated intervention."
            event.status = "Resolved"
            
            # 2. Simulation Generation
            scenario = RecommendationScenario(
                event_id=event.event_id,
                scenario_type="Automated Price Adjustment",
                description="Decrease price by 10% to regain lost volume.",
                projected_recovery_pct=15.0,
                projected_revenue_gain=product.base_price * 50
            )
            db.add(scenario)
            
            # 3. Revenue Impact & Alerts
            demand_loss = event.drift_score * 120 
            revenue_at_risk = demand_loss * product.base_price * 7
            
            if revenue_at_risk > 50000:
                severity = "Critical"
            elif revenue_at_risk > 25000:
                severity = "High Risk"
            elif revenue_at_risk > 5000:
                severity = "Medium Risk"
            else:
                severity = "Low Risk"
                
            if severity in ["Critical", "High Risk", "Medium Risk"]:
                alert = AlertEvent(
                    event_id=event.event_id,
                    severity=severity,
                    message=f"{product.product_name} at {store.store_name} has ${revenue_at_risk:,.2f} at risk."
                )
                db.add(alert)
                db.flush() # Ensure alert_id is generated
                dispatch_notifications(db, alert, product, store, revenue_at_risk)
                alerts_generated += 1
                
        run.status = "Success"
        run.anomalies_detected = anomalies_detected
        run.alerts_generated = alerts_generated
        run.duration_seconds = time.time() - start_time
        db.commit()
        
        return run.run_id
    except Exception as e:
        run.status = f"Failed: {str(e)}"
        run.duration_seconds = time.time() - start_time
        db.commit()
        return None
    finally:
        db.close()
