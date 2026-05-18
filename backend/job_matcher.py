import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

# ================= LOAD DATA =================
base_dir = os.path.dirname(__file__)
file_path = os.path.join(base_dir, '../dataset/jobs.csv')
jobs = pd.read_csv(file_path)

# ================= GLOBAL SKILLS (100+) =================
GLOBAL_SKILLS = set([
# Programming
"python","java","c","c++","javascript","typescript","go","rust","ruby","php",

# Web
"html","css","react","angular","vue","node","express","bootstrap",

# Backend
"django","flask","spring","laravel","rest api","graphql","api",

# Database
"sql","mysql","postgresql","mongodb","firebase",

# Data / AI
"excel","power bi","tableau","pandas","numpy","machine learning",
"deep learning","nlp","tensorflow","keras","scikit-learn",
"data analysis","statistics","data visualization",

# Cloud / DevOps
"aws","azure","gcp","docker","kubernetes","ci/cd","jenkins","terraform",

# Security
"cybersecurity","penetration testing","encryption","network security",

# Mobile
"android","kotlin","swift","react native","flutter",

# Tools
"git","github","linux","jira","postman",

# Business
"marketing","sales","business analysis","finance","accounting",
"project management","product management",

# Soft skills
"leadership","communication","problem solving","teamwork",

# Design
"ui","ux","figma","photoshop",

# Others
"seo","digital marketing","content writing",
"research","analytics","customer service"
])

# ================= CLEAN SKILL EXTRACTION =================
def extract_skills(text):
    text = text.lower()
    found = []

    for skill in GLOBAL_SKILLS:
        if skill in text:
            found.append(skill)

    return list(set(found))

# ================= SEMANTIC MATCH =================
def semantic_similarity(resume_text, job_text):
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1,2))
    vectors = vectorizer.fit_transform([resume_text, job_text])
    return cosine_similarity(vectors[0:1], vectors[1:2])[0][0]

# ================= DOMAIN DETECTION =================
DOMAINS = {
"data": ["data","analysis","sql","analytics"],
"web": ["html","css","javascript","react"],
"ai": ["machine learning","deep learning","nlp"],
"cloud": ["aws","azure","gcp"],
"business": ["marketing","sales","management"],
"design": ["ui","ux","figma"],
"software": ["java","python","c++"]
}

def detect_domain(text):
    text = text.lower()
    scores = {}

    for d, words in DOMAINS.items():
        scores[d] = sum(text.count(w) for w in words)

    return max(scores, key=scores.get)

# ================= LINKEDIN JOBS =================
def get_linkedin_jobs(keyword):
    keyword = keyword.capitalize()

    return [
        {
            "title": f"{keyword} Engineer",
            "company": "Google",
            "link": f"https://www.linkedin.com/jobs/search/?keywords={keyword}"
        },
        {
            "title": f"{keyword} Analyst",
            "company": "Amazon",
            "link": f"https://www.linkedin.com/jobs/search/?keywords={keyword}"
        },
        {
            "title": f"{keyword} Developer",
            "company": "Microsoft",
            "link": f"https://www.linkedin.com/jobs/search/?keywords={keyword}"
        }
    ]

# ================= HR RESUME RANKING =================
def rank_resumes(resume_texts):
    ranked = []

    for text in resume_texts:
        text = text.lower()
        score = 0

        if "python" in text: score += 20
        if "sql" in text: score += 20
        if "project" in text: score += 15
        if "%" in text: score += 15
        if "experience" in text: score += 10
        if "machine learning" in text: score += 20

        ranked.append({
            "preview": text[:100],
            "score": score
        })

    ranked.sort(key=lambda x: x["score"], reverse=True)
    return ranked

# ================= AI FEEDBACK =================
def generate_feedback(resume_text, jobs):
    resume_text = resume_text.lower()
    suggestions = []
    missing_skills = set()

    for job in jobs:
        missing_skills.update(job["missing_skills"])

    # Strong skill feedback
    if missing_skills:
        suggestions.append(
            f"Learn these high-demand skills: {', '.join(list(missing_skills)[:6])}"
        )

    # Resume strength
    if "project" not in resume_text:
        suggestions.append("Add 2–3 strong projects with real-world impact")

    if "%" not in resume_text:
        suggestions.append("Add measurable achievements (e.g., improved accuracy by 25%)")

    if len(resume_text.split()) < 200:
        suggestions.append("Expand resume — add more technical depth")

    if "intern" not in resume_text and "experience" not in resume_text:
        suggestions.append("Add internship or practical experience")

    suggestions.append("Optimize resume with ATS-friendly keywords")

    return suggestions

# ================= MAIN ENGINE =================
def recommend_jobs(resume_text, experience_roles):

    resume_text = resume_text.lower()
    resume_skills = extract_skills(resume_text)

    results = []
    seen = set()

    for _, row in jobs.iterrows():

        title = str(row.get("title",""))
        category = str(row.get("category","")).lower()

        job_text = (
            str(row.get("description","")) + " " +
            str(row.get("skills","")) + " " +
            str(row.get("tools",""))
        ).lower()

        job_skills = extract_skills(job_text)

        # ================= SKILL MATCH =================
        matched = list(set(resume_skills) & set(job_skills))
        missing = list(set(job_skills) - set(resume_skills))

        skill_score = len(matched) / len(job_skills) if job_skills else 0
        semantic_score = semantic_similarity(resume_text, job_text)

        # ================= BONUS =================
        bonus = 0
        domain = detect_domain(resume_text)

        if domain in category:
            bonus += 0.2

        for role in experience_roles:
            if role.lower() in category:
                bonus += 0.2

        # ================= FINAL SCORE =================
        final_score = (semantic_score * 0.6) + (skill_score * 0.4) + bonus

        if final_score < 0.25:
            continue

        if title in seen:
            continue

        seen.add(title)

        # ================= MATCH LEVEL =================
        if final_score > 0.75:
            level = "High"
        elif final_score > 0.5:
            level = "Medium"
        else:
            level = "Low"

        results.append({
            "title": title,
            "score": round(final_score * 100, 2),
            "skills_matched": [s.upper() for s in matched],
            "missing_skills": [s.upper() for s in missing[:5]],
            "match_level": level,
            "reason": f"{len(matched)} relevant skills matched"
        })

    # ================= SORT =================
    results = sorted(results, key=lambda x: x["score"], reverse=True)
    top_jobs = results[:10]

    # ================= AI OUTPUT =================
    feedback = generate_feedback(resume_text, top_jobs)

    return {
        "jobs": top_jobs,
        "feedback": feedback
    }