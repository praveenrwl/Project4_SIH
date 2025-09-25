# scripts/index_data.py

import psycopg2
from elasticsearch import Elasticsearch
from app.db import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

# ✅ Postgres connection
PG_CONN = {
    "dbname": DB_NAME,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "host": DB_HOST,
    "port": DB_PORT,
}

# ✅ Elasticsearch connection
es = Elasticsearch("http://localhost:9200")

def create_index():
    if not es.indices.exists(index="sih_index"):
        es.indices.create(
            index="sih_index",
            body={
                "mappings": {
                    "properties": {
                        "type": {"type": "keyword"},  # candidate / internship
                        "id": {"type": "keyword"},
                        "name": {"type": "text"},
                        "skills": {"type": "text"},
                        "location": {"type": "text"},
                        "title": {"type": "text"},
                        "company_name": {"type": "text"},
                        "industry": {"type": "text"},
                        "job_function": {"type": "text"},
                        "description": {"type": "text"},
                    }
                }
            },
        )
        print("✅ Created index: sih_index")
    else:
        print("ℹ️ Index already exists: sih_index")


def load_candidates():
    conn = psycopg2.connect(**PG_CONN)
    cur = conn.cursor()
    cur.execute("SELECT client_id AS candidate_id, name, location, skills FROM candidates")
    rows = cur.fetchall()
    for row in rows:
        doc = {
            "type": "candidate",
            "id": row[0],
            "name": row[1],
            "location": row[2],
            "skills": row[3],
        }
        es.index(index="sih_index", document=doc, id=f"cand_{row[0]}")
    cur.close()
    conn.close()
    print(f"✅ Indexed {len(rows)} candidates")


def load_internships():
    conn = psycopg2.connect(**PG_CONN)
    cur = conn.cursor()
    cur.execute("""
    SELECT internship_id, title, company_name, industry, job_function,
           description, key_responsibilities, preferred_skills, state, district
    FROM internships
""")

    rows = cur.fetchall()
    for row in rows:
        doc = {
            "type": "internship",
            "id": row[0],
            "title": row[1],
            "company_name": row[2],
            "industry": row[3],
            "job_function": row[4],
            "description": row[5],
        }
        es.index(index="sih_index", document=doc, id=f"intern_{row[0]}")
    cur.close()
    conn.close()
    print(f"✅ Indexed {len(rows)} internships")


if __name__ == "__main__":
    print("🚀 Starting data indexing...")
    create_index()
    load_candidates()
    load_internships()
    print("🎉 Data indexing complete!")
