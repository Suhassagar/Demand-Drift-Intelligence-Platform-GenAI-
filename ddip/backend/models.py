from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date, DateTime, Boolean
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Product(Base):
    __tablename__ = "products"
    product_id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String, index=True)
    category = Column(String, index=True)
    base_price = Column(Float)
    
class Store(Base):
    __tablename__ = "stores"
    store_id = Column(Integer, primary_key=True, index=True)
    store_name = Column(String, index=True)
    city = Column(String)
    region = Column(String)

class Sales(Base):
    __tablename__ = "sales"
    sale_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    store_id = Column(Integer, ForeignKey("stores.store_id"))
    date = Column(Date, index=True)
    quantity_sold = Column(Integer)
    revenue = Column(Float)
    
class Inventory(Base):
    __tablename__ = "inventory"
    inventory_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    store_id = Column(Integer, ForeignKey("stores.store_id"))
    date = Column(Date, index=True)
    stock = Column(Integer)
    
class Promotion(Base):
    __tablename__ = "promotions"
    promotion_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    store_id = Column(Integer, ForeignKey("stores.store_id"), nullable=True)
    discount_percentage = Column(Float)
    start_date = Column(Date)
    end_date = Column(Date)
    description = Column(String)
    
class Weather(Base):
    __tablename__ = "weather"
    weather_id = Column(Integer, primary_key=True, index=True)
    city = Column(String, index=True)
    date = Column(Date, index=True)
    temperature_c = Column(Float)
    rainfall_mm = Column(Float)
    is_extreme = Column(Boolean, default=False)
    
class InvestigationEvent(Base):
    __tablename__ = "investigation_events"
    event_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"))
    store_id = Column(Integer, ForeignKey("stores.store_id"))
    detected_time = Column(DateTime, default=datetime.utcnow)
    drift_score = Column(Float)
    status = Column(String, default="Open")
    severity = Column(String, default="Medium")
    reasoning_summary = Column(String, nullable=True)
    recommended_action = Column(String, nullable=True)
    evidence_breakdown = Column(String, nullable=True) # JSON string
    
    timeline = relationship("InvestigationTimeline", back_populates="event", cascade="all, delete-orphan")
    scenarios = relationship("RecommendationScenario", back_populates="event", cascade="all, delete-orphan")

class InvestigationTimeline(Base):
    __tablename__ = "investigation_timeline"
    timeline_id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("investigation_events.event_id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    description = Column(String)
    
    event = relationship("InvestigationEvent", back_populates="timeline")

class RecommendationScenario(Base):
    __tablename__ = "recommendation_scenarios"
    scenario_id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("investigation_events.event_id"))
    scenario_type = Column(String)
    description = Column(String)
    projected_recovery_pct = Column(Float)
    projected_revenue_gain = Column(Float)
    
    event = relationship("InvestigationEvent", back_populates="scenarios")

class MonitoringRun(Base):
    __tablename__ = "monitoring_runs"
    run_id = Column(Integer, primary_key=True, index=True)
    execution_time = Column(DateTime, default=datetime.utcnow)
    status = Column(String) # Success, Failed
    anomalies_detected = Column(Integer, default=0)
    alerts_generated = Column(Integer, default=0)
    duration_seconds = Column(Float, default=0.0)

class AlertEvent(Base):
    __tablename__ = "alert_events"
    alert_id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("investigation_events.event_id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    severity = Column(String) # Critical, High, Medium, Low
    message = Column(String)
    is_read = Column(Boolean, default=False)
    
    event = relationship("InvestigationEvent")

class NotificationLog(Base):
    __tablename__ = "notification_logs"
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alert_events.alert_id"))
    channel = Column(String) # Email, Slack, Teams
    status = Column(String) # Pending, Sent, Failed
    sent_at = Column(DateTime, default=datetime.utcnow)
    
    alert = relationship("AlertEvent")
