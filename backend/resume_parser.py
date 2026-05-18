import PyPDF2
import docx
import re

# Extract text from PDF
def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text()
    return text


# Extract text from DOCX
def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])


# 🔹 Clean text
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    return text


# 🔹 Skill extraction with frequency
#def extract_skills(text):
    #text = clean_text(text)

    #skills_list = [
        #"python", "java", "c++", "sql", "excel",
        #"machine learning", "data analysis", "power bi",
        #"html", "css", "javascript", "react",
        #"flask", "django", "mongodb", "mysql"
    #]

    #skill_counts = {}

    #for skill in skills_list:
        #count = text.count(skill)
        #if count > 0:
            #skill_counts[skill] = count

    #return skill_counts


# 🔹 Experience detection (ADVANCED )
def extract_experience_role(text):
    text = text.lower()

    patterns = {
        "frontend": r"(frontend|web developer|ui developer)",
        "backend": r"(backend developer|api developer|server)",
        "data": r"(data analyst|data scientist|data analysis)",
        "ml": r"(machine learning engineer|ai engineer)"
    }

    detected_roles = []

    for role, pattern in patterns.items():
        if re.search(pattern, text):
            detected_roles.append(role)

    return list(set(detected_roles))


# 🔹 Industry-Standard ATS Resume Scoring
def calculate_score(text, skills):
    score = 0
    text = text.lower()

    # 1. Contact Info & URLs (10% max)
    contact_score = 0
    if re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text): contact_score += 4  # Email
    if re.search(r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text): contact_score += 3 # Phone
    if "linkedin.com" in text or "github.com" in text: contact_score += 3 # Professional URLs
    score += min(contact_score, 10)

    # 2. Quantifiable Metrics (15% max)
    # Detects numbers, percentages, and financials used to describe impact
    metrics_score = 0
    metrics_score += len(re.findall(r"\b\d+%\b", text)) * 3 # Percentages (e.g. 25%)
    metrics_score += len(re.findall(r"\$\d+", text)) * 3 # Financials (e.g. $1000)
    metrics_score += len(re.findall(r"\b\d+\b", text)) * 1 # Raw numbers
    score += min(metrics_score, 15)

    # 3. Action Verbs (15% max)
    action_verbs = [
        "implemented", "engineered", "orchestrated", "developed",
        "designed", "spearheaded", "optimized", "reduced",
        "increased", "managed", "created", "led", "resolved"
    ]
    verb_matches = sum(1 for verb in action_verbs if verb in text)
    score += min(verb_matches * 3, 15)

    # 4. Skill Depth & ATS Keywords (40% max)
    # Primary skills passed down
    skill_score = min(len(skills) * 4, 25) 
    # ATS Structural Keywords
    ats_keywords = ["experience", "education", "project", "work history", "objective", "summary"]
    ats_matches = sum(1 for kw in ats_keywords if kw in text)
    skill_score += min(ats_matches * 3, 15)
    score += skill_score

    # 5. Length & Formatting (20% max)
    word_count = len(text.split())
    if 300 <= word_count <= 800:
        score += 20 # Sweet spot for 1-2 pages
    elif 150 < word_count < 300 or 800 < word_count < 1200:
        score += 10 # Acceptable but not ideal
    else:
        score += 5  # Too short or too long

    return min(int(score), 100)