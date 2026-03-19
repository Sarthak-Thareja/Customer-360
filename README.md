# Customer 360 SQL Analytics & Data Engineering Pipeline

A complete, end-to-end data engineering and SQL analytics project designed to demonstrate proficiency in Relational Database Design, Synthetic Data Generation, and Advanced MySQL querying.

## 📌 Project Overview
This project simulates an E-commerce platform's backend data warehouse. It features a normalized MySQL schema, a robust Python-based data generator pipeline, and a suite of complex SQL scripts designed to extract actionable business intelligence (Customer Lifetime Value, Churn Analysis, MoM Growth, and Product Affinity).

## 🗄️ Entity Relationship Diagram (ERD) Description
The database (`customer_360`) follows 3rd Normal Form (3NF) and consists of 4 core tables:
1. **Users**: Stores customer demographic and access data (`user_id` is PK).
2. **Products**: Catalog of items sold including cost and pricing (`product_id` is PK).
3. **Orders**: Transactional metadata linking users to their purchase events. Contains a Foreign Key `user_id` (ON DELETE CASCADE).
4. **Order_Items**: The bridging table resolving the Many-to-Many relationship between Orders and Products. Contains Foreign Keys `order_id` and `product_id`. Includes a computed `subtotal` column.

## 🚀 Setup Instructions

### 1. Database Setup
Ensure you have MySQL (8.0+) installed and running.
```bash
# Login to MySQL and execute the schema
mysql -u root -p < schema.sql
```

### 2. Python Environment Setup
The data generator populates the database with 10,000+ realistic rows, logically embedding churned users and high-spending "whales".
```bash
# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install mysql-connector-python pandas faker

# Run the pipeline
python data_generator.py
```

### 3. Running Analytics
Execute the analytical queries to extract insights.
```bash
mysql -u root -p < analytics.sql
```

## 📊 Business Insights Extracted
The `analytics.sql` script answers critical business questions:
- **Churn Analysis**: Identifies users who have slipped away (no purchases in 30+ days). Crucial for targeted re-engagement email campaigns.
- **Customer Lifetime Value (LTV)**: Ranks top-spending customers using Window Functions (`RANK()`), allowing the business to locate VIPs and offer loyalty rewards.
- **RFM Segmentation**: Categorizes the customer base into actionable segments ('Champions', 'At Risk', 'New') based on Recency, Frequency, and Monetary metrics.
- **Monthly Revenue Growth**: Tracks Month-over-Month (MoM) performance using CTEs and the `LAG()` function to spot seasonal trends.
- **Product Affinity (Market Basket)**: Reveals which products are frequently bought together, laying the groundwork for a recommendation engine and bundled discounting.

## ⚙️ Optimization Techniques Used
- **Strict Referential Integrity**: Utilized `ON DELETE CASCADE` to prevent orphaned records and maintain data hygiene.
- **Composite Indexing**: 
  - `idx_user_order_date` on `orders(user_id, order_date)` speeds up per-user recency filtering.
  - `idx_order_product` on `order_items(order_id, product_id)` exponentially speeds up the heavy joins in the Product Affinity query.
- **CTEs (Common Table Expressions)**: Replaced messy subqueries with CTEs for readability and layered aggregations (e.g., LTV and MoM growth).
- **Window Functions**: Leveraged `RANK()` and `LAG()` over traditional self-joins to calculate running metrics efficiently.
- **EXPLAIN ANALYZE**: Profiled the Market Basket query to ensure indexes are utilized effectively during execution.
