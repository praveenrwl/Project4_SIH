# ingest_candidates.py
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


import pandas as pd
from sentence_transformers import SentenceTransformer
from app.db import get_db_connection
from elasticsearch import Elasticsearch

# --------------------------
# Step 0: Elasticsearch client
# --------------------------
es = Elasticsearch(["http://localhost:9200"])
if not es.ping():
    print("❌ Elasticsearch connection failed")
    exit()
print("✅ Elasticsearch connected")

# --------------------------
# Step 1: Load CSV
# --------------------------
df = pd.read_csv("../data/c1.csv")
print("Loaded candidates:", len(df))
print(df.head())

# --------------------------
# Step 1a: Rename CSV columns to match DB fields
# --------------------------
df.rename(columns={
    'Client_ID': 'client_id',
    'Name': 'name',
    'Phone Number': 'phone_number',
    'Email': 'email',
    'Location (City-State)': 'location',
    'Course': 'course',
    'Stream/Specialization': 'stream',
    'Board/University': 'board_university',
    'Institute': 'institute',
    'Year of Passing': 'year_of_passing',
    'Score Type': 'score_type',
    'Score': 'score',
    'Skills': 'skills',
    'Gender': 'gender',
    'Category/Social Group': 'category'
}, inplace=True)

print("Columns after rename:", df.columns.tolist())

# --------------------------
# Step 2: Generate embeddings
# --------------------------
model = SentenceTransformer('all-MiniLM-L6-v2')

def generate_embedding(row):
    # Use skills + location for embedding
    text = f"{row['skills']} {row['location']}"
    embedding = model.encode(text)
    return embedding

df['embedding'] = df.apply(generate_embedding, axis=1)
print("✅ Embeddings generated")
print("Embedding shape example:", df['embedding'][0].shape)

# --------------------------
# Step 3: Connect to Postgres
# --------------------------
conn, cursor = get_db_connection()
if not conn or not cursor:
    exit()

# --------------------------
# Step 4: Insert candidate metadata into Postgres
# --------------------------
for _, row in df.iterrows():
    cursor.execute("""
        INSERT INTO candidates (
            client_id, name, phone_number, email, location,
            course, stream, board_university, institute, year_of_passing,
            score_type, score, skills, gender, category
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (client_id) DO NOTHING
    """, (
        row['client_id'], row['name'], row['phone_number'], row['email'], row['location'],
        row['course'], row['stream'], row['board_university'], row['institute'], row['year_of_passing'],
        row['score_type'], row['score'], row['skills'], row['gender'], row['category']
    ))
conn.commit()
print("✅ Metadata inserted into Postgres")

# --------------------------
# Step 5: Insert embeddings + metadata into Elasticsearch
# --------------------------
index_name = "sihdb2025"

for _, row in df.iterrows():
    doc = {
        "doc_type": "candidate",
        "client_id": row['client_id'],
        "name": row['name'],
        "phone_number": row['phone_number'],
        "email": row['email'],
        "location": row['location'],
        "course": row['course'],
        "stream": row['stream'],
        "board_university": row['board_university'],
        "institute": row['institute'],
        "year_of_passing": row['year_of_passing'],
        "score_type": row['score_type'],
        "score": row['score'],
        "skills": row['skills'],
        "gender": row['gender'],
        "category": row['category'],
        "embedding": row['embedding']
    }

    es.index(index="sih_index", id=row['client_id'], body=doc)

print("✅ Candidates pushed to Elasticsearch")