from app.es_client import es

# Check candidate documents
candidate_query = {
    "query": {
        "term": {"doc_type": "candidate"}
    }
}
candidates = es.search(index="sih_index", body=candidate_query, size=5)
print(f"✅ Candidates found: {candidates['hits']['total']['value']}")
for hit in candidates['hits']['hits']:
    source = hit["_source"]
    print(f"- Candidate: {source.get('name')} | Skills: {source.get('skills')}")

print("\n" + "-"*50 + "\n")

# Check internship documents
internship_query = {
    "query": {
        "term": {"doc_type": "internship"}
    }
}
internships = es.search(index="sih_index", body=internship_query, size=5)
print(f"✅ Internships found: {internships['hits']['total']['value']}")
for hit in internships['hits']['hits']:
    source = hit["_source"]
    print(f"- Internship: {source.get('title')} | Company: {source.get('company_name')}")
