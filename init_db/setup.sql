-- ======================================================
-- setup.sql
-- Initializes the dvdrental database on first Docker run
-- ======================================================

-- 1. Create Gold Fact Table (Main Analytics Table)
CREATE TABLE IF NOT EXISTS public.fact_rental_gold (
    rental_id SERIAL PRIMARY KEY,
    rental_date TIMESTAMP,
    return_date TIMESTAMP,
    title VARCHAR(255),
    amount DECIMAL(10,2),
    customer_name VARCHAR(255),
    category VARCHAR(100),
    store_id INT
);

-- ======================================================
-- 2. Create Time Dimension Table
-- Useful for BI tools like Power BI, Tableau, Streamlit
-- ======================================================
CREATE TABLE IF NOT EXISTS public.dim_time (
    time_key TIMESTAMP PRIMARY KEY,
    hour INT,
    day INT,
    month INT,
    year INT,
    weekday VARCHAR(20)
);

-- ======================================================
-- 3. Insert Test Record (System Validation)
-- ======================================================
INSERT INTO public.fact_rental_gold (
    rental_date,
    title,
    amount,
    customer_name,
    category
)
VALUES (
    CURRENT_TIMESTAMP,
    'System Boot Check',
    0.00,
    'System',
    'Setup'
);

-- ======================================================
-- 4. Set Table Ownership
-- Ensures correct permissions for PostgreSQL user
-- ======================================================
ALTER TABLE public.fact_rental_gold OWNER TO postgres;