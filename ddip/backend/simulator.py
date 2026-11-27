import random
from datetime import date, timedelta
from database import engine, SessionLocal, Base
from models import Product, Store, Sales, Inventory, Promotion, Weather

def init_db():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

def generate_base_data(db):
    print("Generating Stores and Products...")
    
    # Check if data already exists
    if db.query(Store).first():
        print("Data already exists. Skipping base generation.")
        return
        
    stores = [
        Store(store_name="Downtown Hub", city="New York", region="East"),
        Store(store_name="Uptown Express", city="New York", region="East"),
    ]
    db.add_all(stores)
    
    products = [
        Product(product_name="Premium Almond Milk", category="Dairy", base_price=4.99),
        Product(product_name="Organic Sunscreen", category="Personal Care", base_price=12.50),
        Product(product_name="Umbrella Auto-Open", category="Accessories", base_price=15.00),
        Product(product_name="Ice Cream Pint (Vanilla)", category="Frozen", base_price=5.99)
    ]
    db.add_all(products)
    
    db.commit()
    return stores, products

def generate_time_series(db, days=90):
    print(f"Generating {days} days of baseline time series data...")
    stores = db.query(Store).all()
    products = db.query(Product).all()
    
    start_date = date.today() - timedelta(days=days)
    
    for i in range(days):
        current_date = start_date + timedelta(days=i)
        
        # Weather generation (mostly normal)
        temp = random.uniform(15.0, 25.0)
        rain = random.uniform(0.0, 2.0)
        is_extreme = False
        
        # 1. Weather Injection Event (e.g., Heavy rain 5 days ago)
        if i == days - 5:
            rain = 45.0 # Heavy rain
            temp = 12.0
            is_extreme = True
            print(f"Injecting Extreme Weather Event on {current_date}")
            
        weather = Weather(
            city="New York", 
            date=current_date, 
            temperature_c=temp, 
            rainfall_mm=rain, 
            is_extreme=is_extreme
        )
        db.add(weather)
        
        # Sales and Inventory Generation
        for store in stores:
            for product in products:
                # Base expected sales (with some random noise)
                base_sales = random.randint(30, 50)
                
                # 2. Competitor Promo Injection Event (Milk sales drop)
                # Let's say 2 days ago, a competitor ran a huge milk promo
                if i == days - 2 and product.product_name == "Premium Almond Milk":
                    base_sales = int(base_sales * 0.4) # 60% drop
                    print(f"Injecting Competitor Promo Impact (Sales Drop) on {current_date} for {product.product_name}")
                
                # Weather Impact
                if is_extreme and product.product_name == "Umbrella Auto-Open":
                    base_sales = int(base_sales * 3.5) # Spike
                if is_extreme and product.product_name == "Ice Cream Pint (Vanilla)":
                    base_sales = int(base_sales * 0.5) # Drop
                    
                sale = Sales(
                    product_id=product.product_id,
                    store_id=store.store_id,
                    date=current_date,
                    quantity_sold=base_sales,
                    revenue=base_sales * product.base_price
                )
                
                # Inventory is generally restocked
                stock_level = random.randint(100, 500)
                inv = Inventory(
                    product_id=product.product_id,
                    store_id=store.store_id,
                    date=current_date,
                    stock=stock_level
                )
                
                db.add(sale)
                db.add(inv)
                
    db.commit()

if __name__ == "__main__":
    init_db()
    db = SessionLocal()
    generate_base_data(db)
    generate_time_series(db, days=90)
    db.close()
    print("Digital Twin Simulation Complete! Database populated.")
