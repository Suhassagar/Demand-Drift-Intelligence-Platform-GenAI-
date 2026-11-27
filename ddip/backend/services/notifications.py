import time
from datetime import datetime
from models import NotificationLog

def dispatch_notifications(db, alert, product, store, revenue_at_risk):
    """
    Mock dispatcher for sending notifications to Email, Slack, and Teams.
    """
    channels = ["Email", "Slack", "Teams"]
    logs = []
    
    # 1. Create Pending Logs
    for channel in channels:
        log = NotificationLog(
            alert_id=alert.alert_id,
            channel=channel,
            status="Pending",
            sent_at=datetime.utcnow()
        )
        db.add(log)
        logs.append(log)
        
    db.commit()
    
    # 2. Simulate sending process
    for log in logs:
        try:
            # Simulate network delay
            time.sleep(0.5)
            
            # Print mock notification to console
            print(f"\n[NOTIFICATION ENGINE] Sending {log.channel} Alert...")
            print(f"To: executives@ddip.ai")
            print(f"Subject: {alert.severity} Risk Detected - {product.product_name}")
            print(f"Body: {alert.message} | Potential Loss: ${revenue_at_risk:,.2f}")
            
            log.status = "Sent"
            log.sent_at = datetime.utcnow()
        except Exception as e:
            print(f"[NOTIFICATION ENGINE] Failed to send {log.channel}: {e}")
            log.status = "Failed"
            
    db.commit()
    print("[NOTIFICATION ENGINE] All notifications dispatched.\n")
