from faker import Faker
import pandas as pd
import random
import datetime

fake = Faker()

columns = ["Internship ID", "Internship Title", "Company Name", "Industry / Sector", "Job Function / Area / Field", 
           "Description", "Key Responsibilities", "Eligibility Criteria", "Preferred Skills / Competencies", 
           "Certifications Required", "Language Proficiency", "Affirmative Action Quota", "Development Initiative Area", 
           "Past Internship Participation", "Internship Capacity", "State", "District", "Address", "Work Mode", 
           "Internship Duration", "Start Date & End Date", "Stipend / Compensation", "Work Hours", "Flexibility", "Benefits"]

job_titles = ["Mechanical Technician", "Social Media Coordinator Intern", "Data Analyst Intern", "Software Developer Intern", "Quality Control Inspector", "Marketing Executive Intern"]
company_names = ["Tata Motors", "Infosys", "Wipro", "Reliance", "Maruti Suzuki", "Hero MotoCorp", "Larsen & Toubro"]
industries = ["Automobile", "Corporate", "IT Services", "Manufacturing", "Healthcare", "Engineering"]
job_functions = ["Mechanical Maintenance", "Digital Marketing", "Data Analysis", "Software Development", "Quality Assurance", "Sales & Marketing"]
eligibility = ["Diploma in Mechanical Engineering", "Diploma in Marketing Management", "Diploma in Computer Science Engineering", "Diploma in Electrical Engineering"]
skills = ["Mechanical tools handling, Preventive maintenance, Technical drawing reading", "Social Media, Content Creation, Analytics", "Python, SQL, Data Visualization", "C Programming, Debugging, Communication"]
certifications = ["Certified Maintenance & Reliability Professional (CMRP)", "Social Media Certification", "Python Programming Certification", "Certified Quality Technician (CQT)", "Java Certification"]
languages = ["English, Hindi", "English, Hindi, Marathi", "English, Hindi, Tamil", "English, Hindi, Kannada"]
affirmative_quotas = ["OBC, Women", "SC, PwD", "General", "EWS, Women"]
development_area = ["Urban", "Rural", "Aspirational District"]
past_participation = ["Yes", "No"]
states = ["Maharashtra", "Karnataka", "Tamil Nadu", "Delhi", "Gujarat", "Haryana"]
districts = ["Pune", "Bangalore", "Chennai", "Mumbai", "Ahmedabad", "Gurugram"]
work_modes = ["Onsite", "Remote", "Hybrid"]
durations = ["1 month", "2 months", "3 months", "6 months"]
stipends = ["₹3000/month", "₹4000/month", "₹5000/month", "₹6000/month"]
work_hours = ["9 AM - 5 PM", "8 AM - 4 PM", "10 AM - 6 PM", "Flexible"]
flexibility = ["Fixed", "Shift-based", "Flexible"]
benefits = ["Certificate", "PPO consideration", "Industrial training", "Practical exposure"]

start_period = datetime.date(2026, 1, 1)
end_period = datetime.date(2026, 12, 1)

rows = []
for i in range(200):
    internship_id = f"DP-{job_titles[i % len(job_titles)].split()[0]}-INT-{str(i+1).zfill(4)}"
    job_title = job_titles[i % len(job_titles)]
    company = random.choice(company_names)
    industry = random.choice(industries)
    job_func = random.choice(job_functions)
    description = f"Assist in {job_func.lower()} tasks and projects."
    key_responsibilities = f"Support in {job_func.lower()}, documentation, and reporting."
    elig = random.choice(eligibility)
    skill = random.choice(skills)
    cert = random.choice(certifications) if random.random() > 0.3 else ""
    lang = random.choice(languages)
    quota = random.choice(affirmative_quotas)
    dev_area = random.choice(development_area)
    past_part = random.choice(past_participation)
    capacity = random.randint(10, 30)
    state = random.choice(states)
    district = random.choice(districts)
    address = f"{fake.street_address()}, {district}"
    work_mode = random.choice(work_modes)
    duration = random.choice(durations)
    start_date = fake.date_between(start_date=start_period, end_date=end_period)
    end_date = (start_date + pd.DateOffset(months=int(duration.split()[0]))).strftime('%Y-%m-%d')
    start_date = start_date.strftime('%Y-%m-%d')
    date_range = f"{start_date} to {end_date}"
    stipend = random.choice(stipends)
    work_hrs = random.choice(work_hours)
    flex = random.choice(flexibility)
    benefit = ", ".join(random.sample(benefits, random.randint(1, 3)))

    row = [internship_id, job_title, company, industry, job_func, description, key_responsibilities, elig, skill, cert,
           lang, quota, dev_area, past_part, capacity, state, district, address, work_mode, duration, date_range, stipend,
           work_hrs, flex, benefit]

    rows.append(row)

df = pd.DataFrame(rows, columns=columns)
df.to_csv("dummy_internship_data.csv", index=False)
print("Dummy internship data with realistic addresses created in dummy_internship_data.csv")
