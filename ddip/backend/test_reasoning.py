from database import SessionLocal
from models import InvestigationEvent, Product, Store
from services.agents import JudgeAgent
import os
from dotenv import load_dotenv

load_dotenv() # Load GEMINI_API_KEY if present

def test():
    db = SessionLocal()
    
    print("Fetching active Investigation Events...\n")
    events = db.query(InvestigationEvent).filter(InvestigationEvent.status == "Open").all()
    
    if not events:
        print("No open events to investigate.")
        return
        
    for event in events:
        product = db.query(Product).filter_by(product_id=event.product_id).first()
        store = db.query(Store).filter_by(store_id=event.store_id).first()
        
        print(f"--- Investigating Event #{event.event_id}: {product.product_name} at {store.store_name} ---")
        
        # This calls the Agent Network
        result = JudgeAgent(db, event, product, store)
        
        # Save the AI's conclusion to the database
        event.reasoning_summary = f"{result.get('primary_cause')} ({result.get('confidence')}). {result.get('reasoning_summary')}"
        event.recommended_action = result.get('recommended_action')
        event.evidence_breakdown = result.get('evidence_breakdown')
        event.severity = "High" if event.drift_score > 5 else "Medium"
        event.status = "Resolved"
        db.commit()
        
        print(f"Primary Cause: {result.get('primary_cause')}")
        print(f"Confidence: {result.get('confidence')}")
        print(f"Summary: {result.get('reasoning_summary')}")
        print(f"Action: {result.get('recommended_action')}\n")

    print("Investigation complete. Events updated to 'Resolved'.")
    db.close()

if __name__ == "__main__":
    test()
