from elasticsearch import Elasticsearch

# --- Connect to Elasticsearch ---
es = Elasticsearch(["http://localhost:9200"])

if not es.ping():
    print("Elasticsearch connection failed ❌")
    exit()
else:
    print("Elasticsearch is connected ✅")

# --- Index name ---
index_name = "sihdb2025"

# --- Delete index if exists ---
if es.indices.exists(index=index_name):
    es.indices.delete(index=index_name)
    print(f"Deleted existing index {index_name}")

# --- Create index with proper mapping ---
mapping = {
    "mappings": {
        "properties": {
            "doc_type": {"type": "keyword"},       # candidate / internship / pref
            "client_id": {"type": "keyword"},
            "internship_id": {"type": "keyword"},

            # Candidate (C1)
            "name": {"type": "text"},
            "skills": {"type": "text"},
            "education": {"type": "text"},
            "location": {"type": "keyword"},
            "category": {"type": "keyword"},

            # Internship (I1)
            "title": {"type": "text"},
            "company_name": {"type": "text"},
            "industry": {"type": "keyword"},
            "job_function": {"type": "text"},
            "eligibility": {"type": "text"},
            "preferred_skills": {"type": "text"},
            "capacity": {"type": "integer"},
            "state": {"type": "keyword"},
            "district": {"type": "keyword"},
            "work_mode": {"type": "keyword"},
            "duration": {"type": "text"},
            "stipend": {"type": "text"},

            # Preferences (C2 - dynamic)
            "location_pref": {"type": "keyword"},
            "sector_interest": {"type": "keyword"},
            "language_pref": {"type": "keyword"},
            "availability": {"type": "text"},

            # Embedding
            "embedding": {"type": "dense_vector", "dims": 384}
        }
    }
}

es.indices.create(index=index_name, body=mapping)
print(f"Created index {index_name} ✅")
