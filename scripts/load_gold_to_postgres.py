import pandas as pd
import s3fs
import json
import numpy as np
from sqlalchemy import create_engine

# ======================================================
# 1. CONFIGURATION
# ======================================================

# -------- MinIO / S3 --------
S3_ENDPOINT = "http://localhost:9000"
S3_KEY = "minioadmin"
S3_SECRET = "minioadmin"

# -------- PostgreSQL --------
PG_USER = "postgres"
PG_PASSWORD = "postgres"
PG_HOST = "localhost"
PG_PORT = "5432"
PG_DB = "dvdrental"
PG_SCHEMA = "public"

# -------- Gold Layer Tables --------
GOLD_TABLES = {
    "fact_rental_gold": "s3://gold/fact_rental_gold.parquet",
    "dim_time": "s3://gold/dim_time.parquet",
    "gold_kpi_category": "s3://gold/gold_kpi_category.parquet"
}

# ======================================================
# 2. UTILITY FUNCTIONS
# ======================================================

def convert_array_columns_to_json(df: pd.DataFrame) -> pd.DataFrame:
    """
    Converts columns containing Python lists or NumPy arrays
    into JSON strings for PostgreSQL compatibility.
    """
    for col in df.columns:
        if df[col].apply(lambda x: isinstance(x, (list, np.ndarray))).any():
            df[col] = df[col].apply(
                lambda x: json.dumps(list(x)) if isinstance(x, (list, np.ndarray)) else x
            )
    return df


# ======================================================
# 3. CONNECTION SETUP
# ======================================================

print("🔌 Connecting to MinIO...")
fs = s3fs.S3FileSystem(
    key=S3_KEY,
    secret=S3_SECRET,
    client_kwargs={"endpoint_url": S3_ENDPOINT}
)

print("🔌 Connecting to PostgreSQL...")
engine = create_engine(
    f"postgresql+psycopg2://{PG_USER}:{PG_PASSWORD}@{PG_HOST}:{PG_PORT}/{PG_DB}"
)

# ======================================================
# 4. LOAD GOLD LAYER INTO POSTGRESQL
# ======================================================

for table_name, s3_path in GOLD_TABLES.items():
    print(f"\n📥 Reading {table_name} from MinIO...")

    # Load parquet file from MinIO
    df = pd.read_parquet(s3_path, filesystem=fs)
    print(f"   ➜ {len(df)} rows loaded")

    # Convert complex columns
    print("🧹 Converting array columns to JSON format...")
    df = convert_array_columns_to_json(df)

    # Load into PostgreSQL
    print(f"📤 Loading {table_name} into PostgreSQL warehouse...")

    df.to_sql(
        table_name,
        engine,
        schema=PG_SCHEMA,
        if_exists="replace",   # Refresh warehouse tables
        index=False,
        method="multi",
        chunksize=1000
    )

    print(f"✅ {table_name} loaded successfully")

print("\n🎉 SUCCESSFULLY LOADED INTO POSTGRESQL WAREHOUSE")