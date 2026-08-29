# DVD Rental Data Engineering Pipeline
This project implements a full End-to-End Data Pipeline using the DVD Rental database. It covers the entire lifecycle: from automated extraction (PostgreSQL to MinIO) to advanced analytics and an interactive BI dashboard.

# Project Architecture

The system is structured into three core data layers:

🟫 Bronze Layer (Raw Data)
Extracts raw tables from PostgreSQL
Stores them in MinIO as Parquet files
Acts as immutable raw storage

🟦 Silver Layer (Cleaned Data)
Cleans and standardizes datasets
Handles missing values and data types
Builds relational joins across core tables
Produces analytics-ready datasets (fact tables)

🟨 Gold Layer (Business Data)
Creates final analytical models
Builds fact_rental_gold and dim_time
Generates KPI-ready datasets
Loads warehouse tables into PostgreSQL
![Architecture](pictures/architecture.png)



# 📂 Directory Structure

## 1. Core Pipeline (/scripts)
bronze_extract.py → Extracts raw data from PostgreSQL into MinIO (Bronze Layer)
save_silver.py → Cleans and transforms raw data into structured datasets (Silver Layer)
save_gold.py → Builds fact/dimension tables and KPI datasets (Gold Layer)
load_gold_to_postgres.py → Loads Gold layer into PostgreSQL warehouse
refresh_gold_views.py → Optional performance optimization using materialized views
## 2. Submission Layer (Root Directory)
1_setup_validate.py → Validates database and environment setup
2_data_exploration.py → Exploratory analysis of raw data (Bronze layer)
3_data_relationships.py → Builds and validates merged datasets (Silver layer)
4_analysis.py → Generates KPIs and business insights (Gold layer)
5_dashboard.py → Streamlit dashboard for interactive analytics

## 3. Outputs (/exports)
tables/ → Silver and Gold structured datasets
results/ → KPI outputs (CSV files)

# How to Run the Project

# 1. Prerequisites

- Docker Desktop:

- PostgreSQL and MinIO containers must be running.

- Python 3.8: Virtual environment (venv) recommended.

# 2. Environment Setup

## Bash


### Create and activate virtual environment

- python -m venv venv
- source venv/bin/activate   # Mac/Linux

# Install dependencies

pip install -r requirements.txt


# 3. Initialize Infrastructure & Data

## Bash
all codes must be run in bash because everything has been done already 

## Start services

- docker-compose up -d 


## Drop the database if it exists and create a new one

- docker exec -i -u postgres postgres-source psql -U postgres -c "DROP DATABASE IF EXISTS dvdrental;"

- docker exec -i -u postgres postgres-source psql -U postgres -c "CREATE DATABASE dvdrental;"

## Copy the backup file into the PostgreSQL container

- docker cp postgres/dvdrental.tar postgres-source:/dvdrental.tar

## Restore the backup

- docker exec -i -u postgres postgres-source pg_restore --verbose --no-owner --no-privileges -d dvdrental /dvdrental.tar


# 4. Pipeline Execution (Bash)

The following scripts must be executed sequentially from the project root directory.

## Step 1: Environment Validation
- python 1_setup_validate.py

connect your PGadmin for visualization

 http://localhost:5050/browser/

- name  : dvd-rental
- Host name : postgre-source
- username/database : postgres 
- password : postgres 

## Step 2: Data Exploration (Bronze Layer)
python 2_data_exploration.py

## Step 3: Data Relationships

For this part the MINIO must be running in docker

connect your S3 backets minio 

http://localhost:9001/login

- MINIO_ROOT_USER: minioadmin
- MINIO_ROOT_PASSWORD: minioadmin


change directory to the scripts 

- cd scripts 

- python .\bronze_extract.py 

This code is to extract my raws that is the bronze data and save it in minio my S3 bucket

- python .\save_silver.py

we are processing the data by cleaning and and create the fact rental and the film dimension 

- python .\save_gold.py

we obtained the data Gold by another processing and creating the dim_time , fact_rental_gold and gold_kpi_category all as a parquet file. This new data will be save as the data warehouse for the rest of the pipline . we can also check the notebook where some of the analysis was made silver_to_gold.ipynb and bronze_to_silver.ipynb

- python .\load_gold_to_postgres.py

I'm saving the data gold to postgres as my data warehouse

- Optimisation (Refresh) : 


- python .\refresh_gold_views.py


#### get out of the scripts file using 

- cd ..

- python .\3_data_relationships.py


## Step 4: Analytics & KPIs (Gold Layer)

- python 4_analysis.py

4_analysis.py will generate the CSV files in exports/results/. This is the specific script that "feeds" your Streamlit Dashboard. 

"Once this script is finished, launch the Dashboard to view the results: streamlit run app_visualization.py"


## Step 5: Dashboard

- streamlit run 5_dashboard.py


Here, we can see the visualization base on my data warehouse 

## Data Relationship Mapping

The project uses a star-schema-style model where:

- rental is the central fact table
- inventory connects rentals to films
- film provides descriptive attributes
- customer provides user-level context

## Join Strategy:
- LEFT JOIN used to preserve all rental transactions
- INNER JOIN used for consistent film-category mapping
- NULL handling applied for missing return dates

Business Analysis Themes
1. Customer Analytics
- Customer segmentation
- Lifetime value estimation
- Churn risk identification
Behavioral patterns
2. Revenue Optimization
- Category performance
- Time-based revenue trends
Pricing analysis
3. Inventory & Operations
- Store comparison
- Film turnover analysis
- Stock efficiency
4. Advanced Analytics
- Predictive modeling
- Customer segmentation (RFM)
- Recommendation insights
## Visualization Tools
- PostgreSQL → Data warehouse
- MinIO → Data lake storage
- Pandas → Data processing
- Matplotlib → Static visualization
- Streamlit → Interactive dashboards
- Tableau → Business reporting
## Key Features
- End-to-end data pipeline (PostgreSQL → MinIO → Analytics → Dashboard)
- Medallion architecture implementation
- Clean data modelling with relational joins
- KPI generation for business decision-making
- Scalable analytics structure for BI tools (Tableau / Streamlit)
## Conclusion

This project demonstrates a complete data engineering and analytics workflow that transforms raw transactional DVD rental data into structured, analytics-ready datasets. It showcases strong capabilities in ETL design, data modelling, and business intelligence development.

The final system enables actionable insights across customer behaviour, revenue performance, and operational efficiency, making it suitable for real-world data-driven decision-making.
 