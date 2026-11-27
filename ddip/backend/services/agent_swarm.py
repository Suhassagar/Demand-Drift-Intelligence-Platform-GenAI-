import os
from google import genai
from sqlalchemy.orm import Session
from models import InvestigationEvent, Product, Store
from services.simulator import DigitalTwinSimulator

class SwarmOrchestrator:
    def __init__(self, db: Session, event_id: int):
        self.db = db
        self.event_id = event_id
        
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None
        
        self.event = db.query(InvestigationEvent).filter_by(event_id=event_id).first()
        
    def _get_context(self):
        if not self.event:
            return "Error: Event not found."
            
        product = self.db.query(Product).filter_by(product_id=self.event.product_id).first()
        store = self.db.query(Store).filter_by(store_id=self.event.store_id).first()
        
        return f"""
        THREAT CONTEXT:
        Product: {product.product_name if product else 'Unknown'}
        Location: {store.store_name if store else 'Unknown'} ({store.region if store else 'Unknown'})
        AI Summary: {self.event.reasoning_summary}
        """

    def _call_agent(self, prompt: str) -> str:
        if not self.api_key:
            return "[Mock Agent Reply] I cannot analyze this without an API Key."
            
        try:
            response = self.client.models.generate_content(
                model='gemini-3.5-flash',
                contents=prompt
            )
            return response.text
        except Exception as e:
            return f"Agent Error: {str(e)}"

    def run_war_room(self):
        context = self._get_context()
        if "Error" in context:
            return {"error": context}
            
        # Agent 1: Supply Chain
        sc_prompt = f"""You are the Chief Supply Chain Officer AI.
        Analyze this threat strictly from a logistics and inventory standpoint.
        Suggest exactly 1 concrete action (like inventory transfer). Keep it under 4 sentences.
        {context}"""
        
        sc_reply = self._call_agent(sc_prompt)
        
        # Agent 2: Marketing
        mkt_prompt = f"""You are the Chief Marketing Officer AI.
        Analyze this threat strictly from a demand generation and promotional standpoint.
        Suggest exactly 1 concrete action (like a discount campaign). Keep it under 4 sentences.
        {context}"""
        
        mkt_reply = self._call_agent(mkt_prompt)
        
        # Agent 3: Finance (The Judge)
        fin_prompt = f"""You are the Chief Financial Officer AI. You must read the debate between your two executives and formulate a final Consensus Action Plan.
        
        Supply Chain Officer said: {sc_reply}
        Marketing Officer said: {mkt_reply}
        
        Based on the Context: {context}
        
        Write a final action plan deciding which strategy (or combination) is best for saving revenue. Be highly decisive. Keep it under 4 sentences."""
        
        fin_reply = self._call_agent(fin_prompt)
        
        # We can also simulate the Finance agent's decision!
        if self.event:
            sim = DigitalTwinSimulator(self.db, self.event.product_id)
            sim_result = sim.simulate_price_reduction(15.0, 500) # Mock simulation based on debate
        else:
            sim_result = None
            
        return {
            "threat_id": self.event_id,
            "transcript": [
                {"role": "Supply Chain Agent", "message": sc_reply},
                {"role": "Marketing Agent", "message": mkt_reply},
                {"role": "Finance Agent", "message": fin_reply}
            ],
            "simulator_verification": sim_result
        }
