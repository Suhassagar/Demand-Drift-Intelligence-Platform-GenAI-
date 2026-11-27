import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Product, Sales

class ForecastEngine:
    def __init__(self, db: Session, product_id: int):
        self.db = db
        self.product_id = product_id
        self.product = db.query(Product).filter_by(product_id=product_id).first()
        
    def generate_forecast(self):
        if not self.product:
            return None
            
        # 1. Fetch historical baseline (simplified for mock engine)
        recent_sales = self.db.query(Sales).filter_by(product_id=self.product_id).limit(30).all()
        avg_daily_demand = sum([s.quantity_sold for s in recent_sales]) / len(recent_sales) if recent_sales else 50
        base_price = self.product.base_price
        
        # 2. Simulate ML Projections across windows
        windows = [7, 30, 90]
        forecasts = []
        
        for days in windows:
            # Add stochastic drift over time (further out = more variance)
            drift_factor = 1.0 + (random.uniform(-0.02, 0.01) * (days / 7))
            projected_daily_demand = avg_daily_demand * drift_factor
            
            future_demand = int(projected_daily_demand * days)
            future_revenue = future_demand * base_price
            
            # Risk increases as demand drops below baseline
            risk_pct = max(0.0, (avg_daily_demand - projected_daily_demand) / avg_daily_demand)
            future_risk_value = future_revenue * risk_pct
            
            # Confidence score drops the further out we predict
            confidence_score = max(0.40, 0.95 - (days * 0.005))
            
            forecasts.append({
                "window_days": days,
                "projected_demand": future_demand,
                "projected_revenue": round(future_revenue, 2),
                "revenue_at_risk": round(future_risk_value, 2),
                "confidence_score": round(confidence_score, 2),
                "model_used": "XGBoost-Ensemble (Simulated)"
            })
            
        return {
            "product_id": self.product_id,
            "product_name": self.product.product_name,
            "generated_at": datetime.utcnow().isoformat(),
            "forecasts": forecasts
        }
