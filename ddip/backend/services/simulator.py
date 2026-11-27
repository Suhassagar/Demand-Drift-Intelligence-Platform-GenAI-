import random
from sqlalchemy.orm import Session
from models import Product

class DigitalTwinSimulator:
    def __init__(self, db: Session, product_id: int):
        self.db = db
        self.product_id = product_id
        self.product = db.query(Product).filter_by(product_id=product_id).first()

    def simulate_price_reduction(self, discount_pct: float, current_demand: int):
        """
        Simulates the financial impact of lowering the price.
        Lowering price increases volume (elasticity), but reduces per-unit margin.
        """
        if not self.product:
            return None

        # Price Elasticity of Demand (simulated between 1.2 and 2.5)
        elasticity_factor = random.uniform(1.2, 2.5)
        
        new_price = self.product.base_price * (1 - (discount_pct / 100))
        
        # Calculate demand surge based on elasticity
        demand_increase_pct = (discount_pct / 100) * elasticity_factor
        new_demand = int(current_demand * (1 + demand_increase_pct))
        
        old_revenue = current_demand * self.product.base_price
        new_revenue = new_demand * new_price
        
        revenue_impact = new_revenue - old_revenue
        
        confidence = max(0.4, 0.95 - (discount_pct * 0.01)) # High discount = lower confidence
        
        return {
            "scenario": "Price Reduction",
            "parameters": {"discount_pct": discount_pct},
            "projected_demand": new_demand,
            "demand_increase": new_demand - current_demand,
            "projected_revenue_impact": round(revenue_impact, 2),
            "confidence_score": round(confidence, 2)
        }

    def simulate_inventory_transfer(self, units_to_transfer: int, logistics_cost_per_unit: float = 2.50):
        """
        Simulates moving inventory from a low-demand store to a high-demand store.
        """
        if not self.product:
            return None
            
        # Assuming we can sell 85% of transferred units in the new high-demand region
        sell_through_rate = random.uniform(0.70, 0.95)
        units_sold = int(units_to_transfer * sell_through_rate)
        
        gross_revenue = units_sold * self.product.base_price
        logistics_cost = units_to_transfer * logistics_cost_per_unit
        net_revenue_impact = gross_revenue - logistics_cost
        
        return {
            "scenario": "Inventory Transfer",
            "parameters": {"units_to_transfer": units_to_transfer, "logistics_cost_per_unit": logistics_cost_per_unit},
            "projected_demand_fulfilled": units_sold,
            "projected_revenue_impact": round(net_revenue_impact, 2),
            "logistics_cost": round(logistics_cost, 2),
            "confidence_score": round(random.uniform(0.75, 0.88), 2)
        }
