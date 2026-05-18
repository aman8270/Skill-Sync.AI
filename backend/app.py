import os
import random
import sqlite3
import jwt
import datetime
import uuid
from functools import wraps
from database import create_db
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from resume_parser import (
    extract_text_from_pdf,
    extract_text_from_docx,
    calculate_score,
    extract_experience_role
)

from job_matcher import recommend_jobs, get_linkedin_jobs, semantic_similarity, extract_skills, detect_domain

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey123'
CORS(app)

# ================= INIT =================
create_db()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ================= JWT PROTECTION =================
def token_required(required_role=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):

            token = request.headers.get("Authorization")

            if not token:
                return jsonify({"error": "Token missing"}), 401

            try:
                data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token expired"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Invalid token"}), 401
            except Exception as e:
                return jsonify({"error": str(e)}), 401

            # ROLE CHECK
            if required_role and data.get("role") != required_role:
                return jsonify({"error": "Access denied"}), 403

            return func(*args, **kwargs)

        return wrapper
    return decorator


# ================= HOME =================
@app.route('/')
def home():
    return "Server Running"


# ================= USER RESUME UPLOAD =================
@app.route('/upload', methods=['POST'])
@token_required(required_role="user")   #  PROTECTED
def upload_resume():

    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"})

    file = request.files['file']

    if file.filename == "":
        return jsonify({"error": "Empty filename"})

    safe_filename = secure_filename(f"{uuid.uuid4().hex}_{file.filename}")
    file_path = os.path.join(UPLOAD_FOLDER, safe_filename)
    file.save(file_path)

    try:
        if file.filename.endswith('.pdf'):
            text = extract_text_from_pdf(file_path)
        elif file.filename.endswith('.docx'):
            text = extract_text_from_docx(file_path)
        else:
            return jsonify({"error": "Unsupported file format"})
    except Exception as e:
        return jsonify({"error": f"Text extraction failed: {str(e)}"})
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

    if not text or len(text.strip()) < 50:
        return jsonify({
            "error": "Resume text extraction failed or too short",
            "text_preview": text
        })

    try:
        skills = extract_skills(text)
        experience_roles = extract_experience_role(text)

        skills_list_for_score = list(skills.keys()) if isinstance(skills, dict) else skills
        score = calculate_score(text, skills_list_for_score)

        result = recommend_jobs(text, experience_roles)

        jobs = result.get("jobs", [])
        feedback = result.get("feedback", [])

        linkedin_jobs = get_linkedin_jobs(
            experience_roles[0] if experience_roles else "developer"
        )

    except Exception as e:
        return jsonify({"error": f"Processing failed: {str(e)}"})

    skills_list = list(skills.keys()) if isinstance(skills, dict) else skills

    return jsonify({
        "skills": skills_list,
        "experience_roles": experience_roles,
        "score": int(score),
        "recommended_jobs": jobs,
        "feedback": feedback,
        "linkedin_jobs": linkedin_jobs,
        "text_preview": text[:300]
    })


# ================= HR MULTI-RESUME ANALYSIS =================
@app.route('/hr-upload', methods=['POST'])
@token_required(required_role="hr")   #  PROTECTED
def hr_upload():

    job_desc = ""

    # TEXT INPUT
    if 'job_description' in request.form and request.form['job_description'].strip() != "":
        job_desc = request.form['job_description'].lower()

    # FILE INPUT
    elif 'job_file' in request.files:
        job_file = request.files['job_file']

        if job_file.filename != "":
            safe_job = secure_filename(f"{uuid.uuid4().hex}_{job_file.filename}")
            job_file_path = os.path.join(UPLOAD_FOLDER, safe_job)
            job_file.save(job_file_path)

            try:
                if job_file.filename.endswith('.pdf'):
                    job_desc = extract_text_from_pdf(job_file_path).lower()
                elif job_file.filename.endswith('.docx'):
                    job_desc = extract_text_from_docx(job_file_path).lower()
            except Exception as e:
                return jsonify({"error": f"Failed to read job description file: {str(e)}"})
            finally:
                if os.path.exists(job_file_path):
                    os.remove(job_file_path)

    if not job_desc:
        return jsonify({"error": "Job description required"})

    if 'resumes' not in request.files:
        return jsonify({"error": "No resumes uploaded"})

    files = request.files.getlist("resumes")
    candidates = []

    for file in files:

        if file.filename == "":
            continue

        safe_resume = secure_filename(f"{uuid.uuid4().hex}_{file.filename}")
        file_path = os.path.join(UPLOAD_FOLDER, safe_resume)
        file.save(file_path)

        try:
            if file.filename.endswith('.pdf'):
                text = extract_text_from_pdf(file_path)
            elif file.filename.endswith('.docx'):
                text = extract_text_from_docx(file_path)
            else:
                continue
        except Exception as e:
            continue
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

        if not text:
            continue

        text = text.lower()
        skills = extract_skills(text)

        similarity = semantic_similarity(text, job_desc)
        skill_match = sum(1 for skill in skills if skill in job_desc)

        final_score = (similarity * 0.7) + (skill_match * 0.05)

        candidates.append({
            "name": file.filename,
            "score": round(final_score * 100, 2),
            "skills": list(skills)[:5]
        })

    candidates = sorted(candidates, key=lambda x: x["score"], reverse=True)

    for i, candidate in enumerate(candidates):
        if i == 0:
            candidate["status"] = "Top Candidate"
        elif i < 3:
            candidate["status"] = "Shortlisted"
        else:
            candidate["status"] = "Review Later"

    job_role = detect_domain(job_desc)

    return jsonify({
        "candidates": candidates,
        "job_role": job_role.upper() if job_role else "UNKNOWN"
    })


@app.route('/signup', methods=['POST'])
def signup():
    data = request.json

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "user")   #  ROLE ADDED

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    try:
        hashed_password = generate_password_hash(password)
        role = data.get("role", "user")
        cursor.execute(
            "INSERT INTO users (name, email, password, verified, role) VALUES (?, ?, ?, ?, ?)",
            (name, email, hashed_password, 1, role)
        )
        conn.commit()

    except sqlite3.IntegrityError:
        conn.rollback()
        conn.close()
        return jsonify({"error": "User email already exists"})
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({"error": f"DB error: {str(e)}"})

    conn.close()

    return jsonify({"message": "Signup successful"})

# ================= LOGIN =================
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    )

    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user[3], password):
        token = jwt.encode({
            "email": email,
            "role": user[5],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=5)
        }, app.config['SECRET_KEY'], algorithm="HS256")

        return jsonify({
            "message": "Login success",
            "token": token,
            "role": user[5]
        })
    else:
        return jsonify({"error": "Invalid email or password"})


# ================= RUN =================
if __name__ == '__main__':
    app.run(debug=True)