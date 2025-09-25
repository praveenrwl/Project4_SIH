# backend/app/es_utils.py
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer

# =========================
# ES Client
# =========================
es = Elasticsearch("http://localhost:9200")
model = SentenceTransformer('all-MiniLM-L6-v2')  # 384-d embeddings

INDEX_NAME = "internships"

def create_index():
    if not es.indices.exists(index=INDEX_NAME):
        es.indices.create(
            index=INDEX_NAME,
            body={
                "mappings": {
                    "properties": {
                        "title": {"type": "text"},
                        "description": {"type": "text"},
                        "key_responsibilities": {"type": "text"},
                        "eligibility_criteria": {"type": "text"},
                        "preferred_skills": {"type": "text"},
                        "industry": {"type": "keyword"},
                        "work_mode": {"type": "keyword"},
                        "location": {"type": "keyword"},
                        "capacity": {"type": "integer"},
                        "quota": {"type": "keyword"},
                        "embedding": {"type": "dense_vector", "dims": 384}
                    }
                }
            }
        )
        print("✅ ES Index Created")

def index_internships(internships):
    """internships: list of dicts with internship info"""
    for internship in internships:
        text = " ".join(filter(None, [
            internship.get("title"),
            internship.get("description"),
            internship.get("key_responsibilities"),
            internship.get("eligibility_criteria"),
            internship.get("preferred_skills")
        ]))
        embedding = model.encode(text).tolist()
        es.index(index=INDEX_NAME, id=internship["internship_id"], body={**internship, "embedding": embedding})
    print(f"✅ Indexed {len(internships)} internships")

def search_similar_internships(candidate_embedding, top_k=100):
    """Return top_k similar internships from ES"""
    query_body = {
        "size": top_k,
        "query": {
            "script_score": {
                "query": {"match_all": {}},
                "script": {
                    "source": "cosineSimilarity(params.query_vector, 'embedding') + 1.0",
                    "params": {"query_vector": candidate_embedding}
                }
            }
        }
    }
    res = es.search(index=INDEX_NAME, body=query_body)
    hits = res["hits"]["hits"]
    results = []
    for hit in hits:
        source = hit["_source"]
        source["similarity"] = hit["_score"] - 1.0  # since we added +1.0
        results.append(source)
    return results
