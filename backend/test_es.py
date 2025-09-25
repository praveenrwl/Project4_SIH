# from elasticsearch import Elasticsearch

# es = Elasticsearch(
#     ["http://localhost:9200"],
#     verify_certs=False,         # no TLS verification for local dev
#     ssl_show_warn=False,        # suppress SSL warnings
# )

# try:
#     if es.ping():
#         print("Elasticsearch is connected ✅")
#     else:
#         print("Elasticsearch connection failed ❌ - ping returned False")
# except Exception as e:
#     print("Elasticsearch connection failed ❌")
#     print(e)






# Test db.py

# from app.db import cursor, conn
# cursor.execute("SELECT 1")
# print(cursor.fetchone())


# backend/app/db.py
# import psycopg2

# try:
#     conn = psycopg2.connect(
#         host="localhost",
#         port=5433,
#         database="sihdb2025",
#         user="admin",
#         password="admin123"   # must match docker-compose
#     )
#     cursor = conn.cursor()
#     print("Connected to Postgres ✅")
# except Exception as e:
#     print("Postgres connection failed ❌")
#     print(e)
#     exit()


# from elasticsearch import Elasticsearch
# es = Elasticsearch(["http://localhost:9200"])
# print(es.ping())



# Check all databases
# test_es.py
# from app.db import cursor, conn  # <- import cursor from db.py

# # --- Check all databases ---
# cursor.execute("SELECT datname FROM pg_database;")
# databases = cursor.fetchall()
# print("Databases:", databases)

# # --- Check tables in public schema ---
# cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname='public';")
# tables = cursor.fetchall()
# print("Tables:", tables)


# backend/scripts/clean_internships.py

import pandas as pd
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent  # project4/
DATA_DIR = BASE_DIR / "data"
INPUT_FILE = DATA_DIR / "internships.csv"
OUTPUT_FILE = DATA_DIR / "internships_cleaned.csv"

def clean_internships():
    # Load CSV
    df = pd.read_csv(INPUT_FILE)

    # Keep only columns up to 'Benefits'
    # Assuming 'Benefits' is the 25th column (index 24)
    valid_cols = df.columns[:25]
    df_cleaned = df[valid_cols]

    # Save cleaned CSV
    df_cleaned.to_csv(OUTPUT_FILE, index=False)
    print(f"Cleaned internships saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    clean_internships()
