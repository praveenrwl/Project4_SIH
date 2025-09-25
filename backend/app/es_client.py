# backend/app/es_client.py

from elasticsearch import Elasticsearch
import os
from dotenv import load_dotenv

load_dotenv()

# --- Elasticsearch config from .env or default ---
ES_HOST = os.getenv("ES_HOST", "localhost")
ES_PORT = os.getenv("ES_PORT", "9200")
ES_USER = os.getenv("ES_USER", "elastic")
ES_PASS = os.getenv("ES_PASS", "changeme")  # replace with your password if any

# --- Create Elasticsearch client ---
es = Elasticsearch(
    [f"http://{ES_HOST}:{ES_PORT}"],
    basic_auth=(ES_USER, ES_PASS)
)

# --- Test connection ---
if es.ping():
    print("Elasticsearch is connected ✅")
else:
    print("Elasticsearch connection failed ❌")
    exit()
