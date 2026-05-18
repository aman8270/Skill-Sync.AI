def rewrite_resume(text):
    text = text.lower()
    suggestions = []

    # ==============================
    # GLOBAL SKILL DATABASE (100+)
    # ==============================
    SKILL_CATEGORIES = {
        "Programming": ["python", "java", "c++", "javascript", "typescript", "go", "rust"],
        "Data": ["sql", "excel", "power bi", "tableau", "pandas", "numpy", "data analysis"],
        "AI/ML": ["machine learning", "deep learning", "nlp", "tensorflow", "pytorch"],
        "Web": ["html", "css", "react", "node", "angular", "api"],
        "Cloud": ["aws", "azure", "gcp", "docker", "kubernetes"],
        "Business": ["strategy", "analytics", "business analysis", "consulting"],
        "Marketing": ["seo", "social media", "branding", "advertising"],
        "Finance": ["accounting", "financial analysis", "budgeting", "forecasting"],
        "Design": ["figma", "ui", "ux", "photoshop", "illustrator"],
        "Soft Skills": ["communication", "leadership", "teamwork", "problem solving"]
    }

    detected_categories = []
    missing_categories = []

    # Detect categories
    for category, skills in SKILL_CATEGORIES.items():
        if any(skill in text for skill in skills):
            detected_categories.append(category)
        else:
            missing_categories.append(category)

    # ==============================
    # 1. SKILL DEPTH (DYNAMIC)
    # ==============================
    if len(detected_categories) < 2:
        suggestions.append(
            "Your skillset is too narrow — add complementary skills across domains (e.g., technical + business + tools)"
        )

    if "Programming" in detected_categories and "Data" not in detected_categories:
        suggestions.append(
            "Add data handling skills like SQL, Excel, or Data Analysis to strengthen your profile"
        )

    if "Data" in detected_categories and "Visualization" not in detected_categories:
        suggestions.append(
            "Add data visualization tools like Power BI or Tableau"
        )

    if "Web" in detected_categories and "Cloud" not in detected_categories:
        suggestions.append(
            "Learn deployment tools like AWS or Docker to become industry-ready"
        )

    if "Marketing" in detected_categories and "Analytics" not in detected_categories:
        suggestions.append(
            "Add analytics tools (Google Analytics, Excel) to improve marketing performance tracking"
        )

    if "Design" in detected_categories and "UX" not in text:
        suggestions.append(
            "Include UX principles and user research to strengthen your design profile"
        )

    # ==============================
    # 2. PROJECT QUALITY
    # ==============================
    if "project" not in text:
        suggestions.append(
            "Add 2–3 strong projects with real-world problems, tools used, and measurable impact"
        )
    else:
        if "%" not in text:
            suggestions.append(
                "Quantify your project impact (e.g., improved efficiency by 30%)"
            )

    # ==============================
    # 3. EXPERIENCE CHECK
    # ==============================
    if "intern" not in text and "experience" not in text:
        suggestions.append(
            "Add internship, freelance work, or real-world experience to increase credibility"
        )

    # ==============================
    # 4. ATS OPTIMIZATION
    # ==============================
    if len(text.split()) < 250:
        suggestions.append(
            "Your resume is too short — expand it with more details to improve ATS ranking"
        )

    if "summary" not in text:
        suggestions.append(
            "Add a strong professional summary aligned with your target job role"
        )

    # ==============================
    # 5. KEYWORD IMPROVEMENT (SMART)
    # ==============================
    top_keywords = [
        "optimization", "analysis", "management", "strategy",
        "development", "implementation", "performance", "scalable"
    ]

    missing_keywords = [k for k in top_keywords if k not in text]

    if missing_keywords:
        suggestions.append(
            f"Improve ATS score by adding impactful keywords: {', '.join(missing_keywords[:4])}"
        )

    # ==============================
    # 6. STRUCTURE & QUALITY
    # ==============================
    suggestions.append(
        "Use bullet points and avoid long paragraphs for better readability"
    )

    suggestions.append(
        "Ensure consistent formatting (fonts, spacing, alignment)"
    )

    suggestions.append(
        "Avoid using images, icons, or tables — ATS systems may reject them"
    )

    # ==============================
    # 7. FINAL HIGH-LEVEL ADVICE
    # ==============================
    suggestions.append(
        "Customize your resume for each job role instead of using a generic version"
    )

    suggestions.append(
        "Focus on impact-driven statements rather than listing responsibilities"
    )

    return suggestions