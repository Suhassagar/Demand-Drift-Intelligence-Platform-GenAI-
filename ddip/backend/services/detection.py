import numpy as np
from datetime import date, timedelta
from sqlalchemy.orm import Session
from models import Sales, InvestigationEvent

def calculate_z_score(current_val, mean, std_dev):
    if std_dev == 0:
        return 0.0
    return (current_val - mean) / std_dev

def calculate_cusum(series, target, k=0.5):
    """
    Basic CUSUM implementation.
    C+ = max(0, previous C+ + (x - target - k))
    C- = max(0, previous C- + (target - x - k))
    Returns the final C+ and C- values.
    """
    c_plus = [0.0]
    c_minus = [0.0]
    std_dev = np.std(series)
    if std_dev == 0: std_dev = 1.0 # prevent division by zero
    
    # Using normalized k (usually 0.5 * std_dev)
    k_norm = k * std_dev
    
    for x in series:
        c_plus.append(max(0.0, c_plus[-1] + (x - target - k_norm)))
        c_minus.append(max(0.0, c_minus[-1] + (target - x - k_norm)))
        
    return c_plus[-1], c_minus[-1]

def run_detection_for_date(db: Session, target_date: date):
    """
    Runs Z-Score and CUSUM anomaly detection for all products/stores on a target date.
    Uses the previous 14 days as the baseline.
    """
    baseline_start = target_date - timedelta(days=14)
    baseline_end = target_date - timedelta(days=1)
    
    # Get all sales for the target date
    target_sales = db.query(Sales).filter(Sales.date == target_date).all()
    
    detected_events = []
    
    for target_sale in target_sales:
        product_id = target_sale.product_id
        store_id = target_sale.store_id
        current_val = target_sale.quantity_sold
        
        # Get baseline sales
        baseline_sales_query = db.query(Sales).filter(
            Sales.product_id == product_id,
            Sales.store_id == store_id,
            Sales.date >= baseline_start,
            Sales.date <= baseline_end
        ).all()
        
        if len(baseline_sales_query) < 7:
            continue # Not enough data for a reliable baseline
            
        baseline_vals = [s.quantity_sold for s in baseline_sales_query]
        
        mean_val = np.mean(baseline_vals)
        std_dev = np.std(baseline_vals)
        
        # 1. Z-Score
        z_score = calculate_z_score(current_val, mean_val, std_dev)
        
        # 2. CUSUM (appending target to see if it breaches threshold)
        c_plus, c_minus = calculate_cusum(baseline_vals + [current_val], mean_val)
        cusum_threshold = 5.0 * (std_dev if std_dev > 0 else 1.0)
        
        # Trigger condition: |Z| > 2 or CUSUM breaches threshold
        is_anomaly = abs(z_score) > 2.0 or c_plus > cusum_threshold or c_minus > cusum_threshold
        
        if is_anomaly:
            # Check if an open event already exists for this product/store to avoid duplicates
            existing_event = db.query(InvestigationEvent).filter(
                InvestigationEvent.product_id == product_id,
                InvestigationEvent.store_id == store_id,
                InvestigationEvent.status == "Open"
            ).first()
            
            if not existing_event:
                event = InvestigationEvent(
                    product_id=product_id,
                    store_id=store_id,
                    drift_score=abs(z_score),
                    status="Open"
                )
                db.add(event)
                detected_events.append(event)
                
    db.commit()
    return detected_events
