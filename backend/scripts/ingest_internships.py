import pandas as pd
from app.db import get_db_connection
from app.es_client import es
from app.embedding_utils import get_embedding
import numpy as np

# --- Load CSV ---
df = pd.read_csv("../data/internships.csv")

# --- Strip spaces from all columns ---
df.columns = df.columns.str.strip()

# --- Rename columns to match PostgreSQL schema ---
df.rename(columns={
    'Internship ID': 'internship_id',
    'Internship Title': 'title',
    'Company Name': 'company_name',
    'Industry / Sector': 'industry',
    'Job Function / Area / Field': 'job_function',
    'Description': 'description',
    'Key Responsibilities': 'key_responsibilities',
    'Eligibility Criteria': 'eligibility_criteria',
    'Preferred Skills / Competencies': 'preferred_skills',
    'Certifications Required': 'certifications_required',
    'Language Proficiency': 'language_proficiency',
    'Affirmative Action Quota': 'affirmative_action_quota',
    'Development Initiative Area': 'development_initiative_area',
    'Past Internship Participation': 'past_internship_participation',
    'Internship Capacity': 'capacity',
    'State': 'state',
    'District': 'district',
    'Address': 'address',
    'Work Mode': 'work_mode',
    'Internship Duration': 'duration',
    'Start Date & End Date': 'start_end_dates',
    'Stipend / Compensation': 'stipend',
    'Work Hours': 'work_hours',
    'Flexibility': 'flexibility',
    'Benefits': 'benefits'
}, inplace=True)

print("Columns after rename:", df.columns.tolist())

# --- Generate embeddings ---
def generate_embedding(row):
    text = f"{row['title']} {row['description']} {row['key_responsibilities']} {row['preferred_skills']}"
    return get_embedding(text)

df['embedding'] = df.apply(generate_embedding, axis=1)
print("✅ Embeddings generated")
print("Embedding shape example:", len(df['embedding'][0]))

# --- Convert NaN -> None for Elasticsearch safe JSON ---
df = df.astype(object).where(pd.notnull(df), None)

# --- Insert into Postgres with UPSERT ---
conn, cursor = get_db_connection()

insert_query = """
INSERT INTO internships (
    internship_id, title, company_name, industry, job_function, description, key_responsibilities,
    eligibility_criteria, preferred_skills, certifications_required, language_proficiency,
    affirmative_action_quota, development_initiative_area, past_internship_participation,
    capacity, state, district, address, work_mode, duration, start_end_dates, stipend,
    work_hours, flexibility, benefits, embedding
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (internship_id) DO UPDATE SET
    title = EXCLUDED.title,
    company_name = EXCLUDED.company_name,
    industry = EXCLUDED.industry,
    job_function = EXCLUDED.job_function,
    description = EXCLUDED.description,
    key_responsibilities = EXCLUDED.key_responsibilities,
    eligibility_criteria = EXCLUDED.eligibility_criteria,
    preferred_skills = EXCLUDED.preferred_skills,
    certifications_required = EXCLUDED.certifications_required,
    language_proficiency = EXCLUDED.language_proficiency,
    affirmative_action_quota = EXCLUDED.affirmative_action_quota,
    development_initiative_area = EXCLUDED.development_initiative_area,
    past_internship_participation = EXCLUDED.past_internship_participation,
    capacity = EXCLUDED.capacity,
    state = EXCLUDED.state,
    district = EXCLUDED.district,
    address = EXCLUDED.address,
    work_mode = EXCLUDED.work_mode,
    duration = EXCLUDED.duration,
    start_end_dates = EXCLUDED.start_end_dates,
    stipend = EXCLUDED.stipend,
    work_hours = EXCLUDED.work_hours,
    flexibility = EXCLUDED.flexibility,
    benefits = EXCLUDED.benefits,
    embedding = EXCLUDED.embedding;
"""

# --- Insert into Elasticsearch ---
for _, row in df.iterrows():
    doc = {
        "doc_type": "internship",
        "internship_id": row['internship_id'],
        "title": row['title'],
        "company_name": row['company_name'],
        "industry": row['industry'],
        "job_function": row['job_function'],
        "description": row['description'],
        "key_responsibilities": row['key_responsibilities'],
        "eligibility_criteria": row['eligibility_criteria'],
        "preferred_skills": row['preferred_skills'],
        "certifications_required": row['certifications_required'],
        "language_proficiency": row['language_proficiency'],
        "affirmative_action_quota": row['affirmative_action_quota'],
        "development_initiative_area": row['development_initiative_area'],
        "past_internship_participation": row['past_internship_participation'],
        "capacity": row['capacity'],
        "state": row['state'],
        "district": row['district'],
        "address": row['address'],
        "work_mode": row['work_mode'],
        "duration": row['duration'],
        "start_end_dates": row['start_end_dates'],
        "stipend": row['stipend'],
        "work_hours": row['work_hours'],
        "flexibility": row['flexibility'],
        "benefits": row['benefits'],
        "embedding": row['embedding']
    }

    es.index(index="sih_index", id=row['internship_id'], body=doc)

print("✅ Internships pushed to Elasticsearch")
