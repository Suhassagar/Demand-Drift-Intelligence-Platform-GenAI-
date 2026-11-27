from database import SessionLocal
from services.detection import run_detection_for_date
from datetime import date, timedelta
from models import InvestigationEvent, Product, Store

def test():
    db = SessionLocal()
    
    # Our simulator injected an extreme weather anomaly 5 days ago
    # and a competitor promo anomaly 2 days ago.
    # Let's run the detector across the last 7 days.
    
    start_test = date.today() - timedelta(days=7)
    
    print("Running Anomaly Detection Engine...")
    total_events = 0
    
    for i in range(8):
        target = start_test + timedelta(days=i)
        events = run_detection_for_date(db, target)
        if events:
            print(f"\n[ALERT] Anomalies detected on {target}:")
            for e in events:
                product = db.query(Product).filter_by(product_id=e.product_id).first()
                store = db.query(Store).filter_by(store_id=e.store_id).first()
                print(f" -> {product.product_name} at {store.store_name} | Drift Score (Z): {e.drift_score:.2f}")
                total_events += 1

    print(f"\nDetection complete. Total new investigation events created: {total_events}")
    db.close()

if __name__ == "__main__":
    test()
