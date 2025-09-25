# backend/app/embedding_utils.py

from sentence_transformers import SentenceTransformer
import numpy as np

# Load embedding model once (MiniLM-L6)
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embedding(text: str):
    """
    Generate a 384-dim embedding for given text
    """
    if not text:
        text = ""
    emb = model.encode(text)
    return emb.tolist()  # convert to list for JSON/ES storage

# Optional test
if __name__ == "__main__":
    sample_text = "Python, Machine Learning, SQL"
    emb = get_embedding(sample_text)
    print(f"Embedding shape: {len(emb)}")
