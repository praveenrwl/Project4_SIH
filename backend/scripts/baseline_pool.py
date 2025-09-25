# backend/app/filter1.py
import pandas as pd
from sentence_transformers import SentenceTransformer, util
from app.db import get_db_connection

# =========================
# CONFIG: SentenceTransformer Model
# =========================
model = SentenceTransformer('all-MiniLM-L6-v2')  # 384-d embeddings

# =========================
# STEP 0: DB Connection
# =========================
conn, cur = get_db_connection()
if not conn or not cur:
    raise ConnectionError("Failed to connect to the database.")

# =========================
# STEP 1: Get Candidate info from mobile number
# =========================
mobile_number = "9701122334"  # example login
cur.execute("""
    SELECT client_id, skills, course, stream
    FROM candidates
    WHERE phone_number = %s
""", (mobile_number,))
candidate = cur.fetchone()

if not candidate:
    raise ValueError("Candidate not found")

client_id, skills, course, stream = candidate

# =========================
# STEP 2: Generate Candidate Embedding
# =========================
candidate_text = " ".join(filter(None, [skills, course, stream]))
candidate_embedding = model.encode(candidate_text, convert_to_tensor=True)

# =========================
# STEP 3: Fetch all internships (Filter 1)
# =========================
cur.execute("""
    SELECT internship_id, title, description, key_responsibilities,
           eligibility_criteria, preferred_skills, industry, work_mode,
           duration, language_proficiency, capacity, affirmative_action_quota
    FROM internships
    WHERE capacity > 0
""")
internships = cur.fetchall()

# =========================
# STEP 4: Generate Internship Embeddings
# =========================
internship_texts = []
internship_data = []

for row in internships:
    (internship_id, title, description, key_responsibilities,
     eligibility_criteria, preferred_skills, industry, work_mode,
     duration, language_proficiency, capacity, affirmative_action_quota) = row
     
    # Concatenate relevant text fields for embedding
    text = " ".join(filter(None, [
        title, description, key_responsibilities,
        eligibility_criteria, preferred_skills, industry,
        work_mode, duration, language_proficiency
    ]))
    internship_texts.append(text)
    
    # Keep all data for later display
    internship_data.append({
        "internship_id": internship_id,
        "title": title,
        "description": description,
        "key_responsibilities": key_responsibilities,
        "eligibility_criteria": eligibility_criteria,
        "preferred_skills": preferred_skills,
        "industry": industry,
        "work_mode": work_mode,
        "duration": duration,
        "language_proficiency": language_proficiency,
        "capacity": capacity,
        "affirmative_action_quota": affirmative_action_quota
    })

# Encode all internships at once
internship_embeddings = model.encode(internship_texts, convert_to_tensor=True)

# =========================
# STEP 5: Compute Semantic Similarity
# =========================
similarities = util.cos_sim(candidate_embedding, internship_embeddings)[0]  # shape = (num_internships,)
similarities_np = similarities.cpu().numpy()

# =========================
# STEP 6: Create DataFrame with similarity scores + all data
# =========================
internships_df = pd.DataFrame(internship_data)
internships_df["similarity"] = similarities_np

# Apply threshold: keep only similarity >= 0.4 (40%)
threshold = 0.4
filtered_df = internships_df[internships_df["similarity"] >= threshold]

# Sort descending similarity (highest match first)
filtered_df = filtered_df.sort_values(by="similarity", ascending=False).reset_index(drop=True)

# =========================
# STEP 7: Show filtered internships
print(f"Filtered internships (similarity >= {threshold*100:.0f}%) for candidate {client_id}:")
print(filtered_df)

# =========================
# CLEANUP
cur.close()
conn.close()
