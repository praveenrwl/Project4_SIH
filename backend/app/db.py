# backend/app/db.py
import psycopg2
import time

DB_HOST = "127.0.0.1"
DB_PORT = 5434
DB_NAME = "sihdb2025"
DB_USER = "admin"
DB_PASSWORD = "admin123"

def get_db_connection():
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            cursor = conn.cursor()
            print("✅ Postgres connection successful")
            return conn, cursor
        except Exception as e:
            print(f"❌ Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                print("❌ All connection attempts failed")
                return None, None

# Use function
conn, cursor = get_db_connection()
