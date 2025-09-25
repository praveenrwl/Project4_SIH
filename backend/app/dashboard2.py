# backend/app/streamlit_app.py
import streamlit as st
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer, util
from db import get_db_connection

# =========================
# CONFIG: SentenceTransformer Model
# =========================
model = SentenceTransformer('all-MiniLM-L6-v2')  # 384-d embeddings

# =========================
# DB Connection
# =========================
conn, cur = get_db_connection()
if not conn or not cur:
    st.error("Failed to connect to the database.")
    st.stop()

st.title("AI Internship Matcher")

# =========================
# STEP 1: Candidate Login
# =========================
mobile_number = st.text_input("Enter your mobile number to login")

if mobile_number:
    cur.execute("""
        SELECT client_id, skills, course, stream
        FROM candidates
        WHERE phone_number = %s
    """, (mobile_number,))
    candidate = cur.fetchone()
    
    if not candidate:
        st.error("Candidate not found")
        st.stop()

    client_id, skills, course, stream = candidate

    # =========================
    # STEP 2: Generate Candidate (C1) embedding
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

    # Prepare internship metadata and texts
    internship_meta = []
    internship_texts = []

    for row in internships:
        (internship_id, title, description, key_responsibilities, eligibility_criteria,
         preferred_skills, industry, work_mode, duration, language_proficiency,
         capacity, quota) = row

        text = " ".join(filter(None, [title, description, key_responsibilities, eligibility_criteria, preferred_skills]))
        internship_texts.append(text)

        internship_meta.append({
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
            "quota": quota
        })

    internship_embeddings = model.encode(internship_texts, convert_to_tensor=True)

    # =========================
    # STEP 4: Filter 1 similarity
    # =========================
    similarities = util.cos_sim(candidate_embedding, internship_embeddings)[0].cpu().numpy()
    threshold = 0.4
    filtered_indices = [i for i, sim in enumerate(similarities) if sim >= threshold]

    filter1_results = [internship_meta[i] for i in filtered_indices]
    filter1_sims = [similarities[i] for i in filtered_indices]

    if not filter1_results:
        st.warning("No internships match your profile above threshold (≥40%).")
        st.stop()

    st.subheader("Filter 1: Similar Internships (≥40%)")
    df_filter1 = pd.DataFrame(filter1_results)
    df_filter1["similarity"] = filter1_sims
    st.dataframe(df_filter1)

    # =========================
    # STEP 5: User Preferences (C2) Input in Form
    # =========================
    st.subheader("Step 2: Select your Preferences (C2)")

    locations = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad"]
    sectors = ["Data Science", "Machine Learning", "Web Development", "Finance", "Marketing"]
    rural_urban_options = ["Rural", "Urban"]
    past_internships_options = ["Yes", "No"]
    work_experience_options = ["0-6 months", "6-12 months", "1-2 years", "2+ years"]
    availability_options = ["Immediate", "1 Month", "3 Months", "6 Months"]
    language_options = ["English", "Hindi", "Tamil", "Telugu", "Kannada"]

    with st.form("preferences_form"):
        location_pref = st.multiselect("Preferred Locations", locations)
        sector_interest = st.multiselect("Sector / Industry Interest", sectors)
        rural_urban = st.radio("Rural / Urban", rural_urban_options)
        past_internship = st.radio("Past Internship done?", past_internships_options)
        work_experience = st.selectbox("Work Experience", work_experience_options)
        availability = st.selectbox("Availability / Duration", availability_options)
        language_pref = st.multiselect("Languages Known", language_options)

        submitted = st.form_submit_button("Submit Preferences")

    # =========================
    # STEP 6: Compute Filter2 (Top 10)
    # =========================
    if submitted:
        c2_text = " ".join(filter(None, [
            " ".join(location_pref),
            " ".join(sector_interest),
            rural_urban,
            past_internship,
            work_experience,
            availability,
            " ".join(language_pref)
        ]))
        c2_embedding = model.encode(c2_text, convert_to_tensor=True)

        # Combine C1 + C2
        combined_embedding = candidate_embedding + c2_embedding

        # Filter1 embeddings for cosine similarity
        filter1_embeds = [
            model.encode(" ".join(filter(None, [
                d["title"], d["description"], d["key_responsibilities"],
                d["eligibility_criteria"], d["preferred_skills"]
            ])), convert_to_tensor=True)
            for d in filter1_results
        ]
        filter1_embeds_tensor = torch.stack(filter1_embeds)

        # Compute similarity
        sims_filter2 = util.cos_sim(combined_embedding, filter1_embeds_tensor)[0].cpu().numpy()

        # Attach combined similarity
        for i, sim in enumerate(sims_filter2):
            filter1_results[i]["combined_similarity"] = sim

        # Sort by combined similarity
        filter2_results = sorted(filter1_results, key=lambda x: x["combined_similarity"], reverse=True)

        st.subheader("Filter 2: Top Recommended Internships")
        st.dataframe(pd.DataFrame(filter2_results[:10]))

st.write("💡 You can re-select preferences to update recommendations.")
