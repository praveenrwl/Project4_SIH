# backend/app/filter2.py

import torch
from sentence_transformers import SentenceTransformer, util
import pandas as pd

# =========================
# CONFIG: Model
# =========================
model = SentenceTransformer('all-MiniLM-L6-v2')  # same model

def filter2_recommendations(candidate_embedding, c2_embedding, filter1_results, top_n=10):
    """
    candidate_embedding: torch tensor of C1
    c2_embedding: torch tensor of C2
    filter1_results: list of dicts with internship metadata
    top_n: number of top internships to return
    """

    combined_embedding = candidate_embedding + c2_embedding

    # Compute embeddings of Filter1 internships
    filter1_embeds = [
        model.encode(
            " ".join(filter(None, [
                d["title"], d["description"], d["key_responsibilities"], 
                d["eligibility_criteria"], d["preferred_skills"]
            ])), convert_to_tensor=True
        )
        for d in filter1_results
    ]

    filter1_embeds_tensor = torch.stack(filter1_embeds)  # Correct conversion

    # Compute similarities
    sims_filter2 = util.cos_sim(combined_embedding, filter1_embeds_tensor)[0].cpu().numpy()

    for i, sim in enumerate(sims_filter2):
        filter1_results[i]["combined_similarity"] = sim

    # Sort by combined similarity
    filter2_results = sorted(filter1_results, key=lambda x: x["combined_similarity"], reverse=True)

    # Return top N
    return filter2_results[:top_n]

# =========================
# Example usage
# =========================
if __name__ == "__main__":
    # Example placeholders (replace with actual embeddings and Filter1 data)
    import torch
    candidate_embedding = torch.rand(384)
    c2_embedding = torch.rand(384)
    filter1_results = [
        {"title": "Data Science Intern", "description": "Work on ML models",
         "key_responsibilities": "", "eligibility_criteria": "", "preferred_skills": "Python, ML"}
    ]
    top10 = filter2_recommendations(candidate_embedding, c2_embedding, filter1_results)
    print(top10)
