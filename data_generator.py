import mysql.connector
from faker import Faker
import pandas as pd
import random
from datetime import datetime, timedelta
import os

# Configuration
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
DB_NAME = 'customer_360'

NUM_USERS = 2500
NUM_PRODUCTS = 100
START_DATE = datetime.now() - timedelta(days=365)
END_DATE = datetime.now()

fake = Faker()

def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )

def generate_users():
    users = []
    for _ in range(NUM_USERS):
        users.append({
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': fake.unique.email(),
            'signup_date': fake.date_time_between(start_date=START_DATE, end_date=END_DATE - timedelta(days=60)),
            'country': fake.country()
        })
    return pd.DataFrame(users)

def generate_products():
    categories = ['Electronics', 'Clothing', 'Home', 'Beauty', 'Sports']
    products = []
    for _ in range(NUM_PRODUCTS):
        price = round(random.uniform(10.0, 1500.0), 2)
        cost = round(price * random.uniform(0.3, 0.7), 2)
        products.append({
            'name': fake.word().capitalize() + " " + fake.word().capitalize(),
            'category': random.choice(categories),
            'price': float(price),
            'cost': float(cost),
            'stock_quantity': random.randint(50, 1000)
        })
    return pd.DataFrame(products)

def generate_orders_and_items(users_df, products_df):
    orders = []
    order_items = []
    order_id_counter = 1
    
    products_list = products_df.to_dict('records')
    for idx, p in enumerate(products_list):
        p['product_id'] = idx + 1

    # Segments: 
    # 20% Churned (No orders in last 45 days)
    # 10% Whales (High frequency, larger orders)
    # 70% Regular
    
    users_list = users_df.to_dict('records')
    num_churn = int(NUM_USERS * 0.20)
    num_whales = int(NUM_USERS * 0.10)
    
    churned_users = set(random.sample(range(1, NUM_USERS + 1), num_churn))
    remaining = [u for u in range(1, NUM_USERS + 1) if u not in churned_users]
    whale_users = set(random.sample(remaining, num_whales))
    
    churn_cutoff_date = datetime.now() - timedelta(days=46)

    for user_idx, user in enumerate(users_list):
        user_id = user_idx + 1
        signup_date = user['signup_date']
        
        is_churned = user_id in churned_users
        is_whale = user_id in whale_users
        
        if is_whale:
            num_orders = random.randint(15, 40)
        else:
            num_orders = random.randint(1, 10)
            
        for _ in range(num_orders):
            if is_churned:
                order_date = fake.date_time_between(start_date=signup_date, end_date=churn_cutoff_date)
            else:
                order_date = fake.date_time_between(start_date=signup_date, end_date=END_DATE)
            
            # Generate items for the order (Whales buy more items)
            num_items = random.randint(3, 8) if is_whale else random.randint(1, 4)
            order_products = random.sample(products_list, num_items)
            
            order_total = 0.0
            current_order_items = []
            for p in order_products:
                qty = random.randint(1, 3) if not is_whale else random.randint(2, 5)
                subtotal = qty * p['price']
                order_total += subtotal
                current_order_items.append({
                    'order_id': order_id_counter,
                    'product_id': p['product_id'],
                    'quantity': qty,
                    'unit_price': p['price']
                })
                
            orders.append({
                'order_id': order_id_counter,
                'user_id': user_id,
                'order_date': order_date,
                'total_amount': order_total,
                'status': random.choices(['pending', 'processing', 'shipped', 'delivered', 'cancelled'], 
                                         weights=[0.05, 0.05, 0.1, 0.75, 0.05])[0]
            })
            
            order_items.extend(current_order_items)
            order_id_counter += 1
            
    return pd.DataFrame(orders), pd.DataFrame(order_items)

def insert_data(conn, table, df):
    cursor = conn.cursor()
    cols = ", ".join([f"`{str(i)}`" for i in df.columns.tolist()])
    placeholders = ", ".join(["%s"] * len(df.columns))
    sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
    
    # Batch insert by formatting to a list of tuples
    data = [tuple(x) for x in df.itertuples(index=False, name=None)]
    cursor.executemany(sql, data)
    conn.commit()
    print(f"Inserted {len(data)} rows into {table}.")
    cursor.close()

def main():
    print("Generating synthetic data...")
    users_df = generate_users()
    products_df = generate_products()
    orders_df, order_items_df = generate_orders_and_items(users_df, products_df)
    
    print("Connecting to DB...")
    try:
        conn = get_connection()
        
        # Ensure correct insertion order to respect foreign keys
        print("Inserting Users...")
        insert_data(conn, 'users', users_df)
        
        print("Inserting Products...")
        insert_data(conn, 'products', products_df[[col for col in products_df.columns if col != 'product_id']])
        
        print("Inserting Orders...")
        insert_data(conn, 'orders', orders_df[[col for col in orders_df.columns if col != 'order_id']])
        
        print("Inserting Order Items...")
        insert_data(conn, 'order_items', order_items_df)
        
        conn.close()
        print("Data generation complete!")
        
    except mysql.connector.Error as err:
        print(f"Error: {err}")

if __name__ == "__main__":
    main()
