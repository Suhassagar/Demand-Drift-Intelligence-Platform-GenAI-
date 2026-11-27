import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os
from models import Product, Sales

MODEL_DIR = "ml_models"
os.makedirs(MODEL_DIR, exist_ok=True)

class RealMLForecaster:
    def __init__(self, db: Session, product_id: int):
        self.db = db
        self.product_id = product_id
        self.product = db.query(Product).filter_by(product_id=product_id).first()
        self.model_path = os.path.join(MODEL_DIR, f"rf_model_prod_{product_id}.joblib")
        
    def _fetch_historical_data(self):
        # Fetch all historical sales data for this product
        sales = self.db.query(Sales).filter_by(product_id=self.product_id).order_by(Sales.date.asc()).all()
        if not sales:
            return None
            
        data = []
        for s in sales:
            data.append({
                "date": pd.to_datetime(s.date),
                "demand": s.quantity_sold,
            })
            
        df = pd.DataFrame(data)
        
        # Feature Engineering for Time Series
        df["day_of_week"] = df["date"].dt.dayofweek
        df["day_of_month"] = df["date"].dt.day
        df["month"] = df["date"].dt.month
        
        # We need a target variable (next day's demand)
        df["target_demand"] = df["demand"].shift(-1)
        df = df.dropna()
        
        return df

    def train_model(self):
        """
        Trains a Random Forest Regressor on the historical data for the product.
        """
        if not self.product:
            return {"error": "Product not found"}
            
        df = self._fetch_historical_data()
        if df is None or len(df) < 10:
            return {"error": "Not enough historical data to train model. Minimum 10 records required."}
            
        X = df[["demand", "day_of_week", "day_of_month", "month"]]
        y = df["target_demand"]
        
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)
        
        # Evaluate
        predictions = model.predict(X)
        mse = mean_squared_error(y, predictions)
        r2 = r2_score(y, predictions)
        
        # Save Model
        joblib.dump(model, self.model_path)
        
        return {
            "message": f"Model successfully trained for {self.product.product_name}",
            "metrics": {
                "mean_squared_error": round(mse, 2),
                "r2_score": round(r2, 4)
            }
        }

    def predict_future(self):
        """
        Predicts future demand and revenue for 7, 30, and 90 day windows using the trained ML model.
        Falls back to Mock forecast if model hasn't been trained yet.
        """
        if not self.product:
            return None
            
        if not os.path.exists(self.model_path):
            return {"error": "Model not trained yet. Please hit /api/ml/train first."}
            
        model = joblib.load(self.model_path)
        
        # Get the latest historical record to start predicting from
        latest_sale = self.db.query(Sales).filter_by(product_id=self.product_id).order_by(Sales.date.desc()).first()
        if not latest_sale:
            return {"error": "No sales data found"}
            
        current_date = pd.to_datetime(latest_sale.date)
        current_demand = latest_sale.quantity_sold
        
        forecasts = []
        windows = [7, 30, 90]
        
        for days_out in windows:
            # We recursively predict out 'days_out' times (simplified auto-regressive)
            sim_demand = current_demand
            sim_date = current_date
            
            for _ in range(days_out):
                sim_date += pd.Timedelta(days=1)
                X_future = pd.DataFrame([{
                    "demand": sim_demand,
                    "day_of_week": sim_date.dayofweek,
                    "day_of_month": sim_date.day,
                    "month": sim_date.month
                }])
                sim_demand = max(0, int(model.predict(X_future)[0]))
                
            projected_revenue = sim_demand * self.product.base_price
            
            # Simple assumption: baseline expected revenue is current demand * price. 
            # If projected is less, that's revenue at risk.
            baseline_revenue = current_demand * self.product.base_price
            revenue_risk = max(0, baseline_revenue - projected_revenue)
            
            # Confidence naturally degrades over time in ML forecasting
            confidence = max(0.40, 0.98 - (days_out * 0.005))
            
            forecasts.append({
                "window_days": days_out,
                "projected_demand": sim_demand,
                "projected_revenue": round(projected_revenue, 2),
                "revenue_at_risk": round(revenue_risk, 2),
                "confidence_score": round(confidence, 2)
            })
            
        return {
            "product_id": self.product_id,
            "product_name": self.product.product_name,
            "engine": "Scikit-Learn Random Forest",
            "forecasts": forecasts
        }
