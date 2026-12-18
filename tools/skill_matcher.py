import re

# ==========================================
# 1. SKILL ALIASES
# ==========================================

SKILL_ALIASES = {
    "sdlc": [
        "sdlc",
        "software development life cycle",
        "software development lifecycle",
        "siklus hidup pengembangan perangkat lunak",
    ],
    "software testing": [
        "software testing",
        "software testing concepts",
        "software tester",
        "pengujian perangkat lunak",
        "pengujian software",
        "pengujian aplikasi",
    ],
    "test cases": [
        "test case",
        "test cases",
        "test case creation",
        "test case design",
        "test case execution",
        "kasus uji",
        "pembuatan test case",
    ],
    "test scenarios": [
        "test scenario",
        "test scenarios",
        "test scenario creation",
        "skenario pengujian",
        "skenario tes",
    ],
    "bug reports": [
        "bug report",
        "bug reports",
        "bug reporting",
        "bug documentation",
        "laporan bug",
        "pelaporan bug",
        "dokumentasi bug",
    ],
    "problem-solving": [
        "problem-solving",
        "problem solving",
        "problem solver",
        "pemecahan masalah",
    ],
    "communication": ["communication", "komunikasi", "communication skills"],
    "teamwork": [
        "teamwork",
        "team work",
        "team collaboration",
        "collaboration",
        "kerja tim",
        "kolaborasi tim",
    ],
    "detail-oriented": [
        "detail-oriented",
        "detail oriented",
        "attention to detail",
        "teliti",
        "ketelitian",
    ],
    "independent work": [
        "independent work",
        "work independently",
        "working independently",
        "bekerja mandiri",
    ],
    "time management": ["time management", "manajemen waktu", "mengatur waktu"],
    "responsibility": [
        "responsibility",
        "responsible",
        "tanggung jawab",
        "bertanggung jawab",
    ],
    "microsoft": ["microsoft", "microsoft office", "pengoperasian microsoft"],
    "database testing": [
        "database testing",
        "database test",
        "pengujian database",
        "testing database",
    ],
    "api testing": ["api testing", "api test", "pengujian api", "testing api"],
    "agile": ["agile", "agile methodology", "metodologi agile"],
    "scrum": ["scrum", "scrum framework"],
    "sql": ["sql", "structured query language"],
    "jira": ["jira"],
    "trello": ["trello"],
    "postman": ["postman"],
}


# ==========================================
# 2. TEXT NORMALIZATION
# ==========================================


def normalize_text(text):
    text = str(text).lower().strip()
    text = re.sub(r"[-_]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


# ==========================================
# 3. CANONICAL SKILL
# ==========================================


def get_canonical_skill(skill):
    normalized_skill = normalize_text(skill)

    for standard, aliases in SKILL_ALIASES.items():
        variations = [standard] + aliases

        if normalized_skill in [normalize_text(item) for item in variations]:
            return standard

    return normalized_skill


# ==========================================
# 4. SKILL VARIATIONS
# ==========================================


def get_skill_variations(skill):
    canonical = get_canonical_skill(skill)

    if canonical in SKILL_ALIASES:
        return [canonical] + SKILL_ALIASES[canonical]

    return [skill]


# ==========================================
# 5. SKILL DETECTION
# ==========================================


def skill_exists(skill, text):
    if not skill or not text:
        return False

    normalized_text = normalize_text(text)

    for variation in get_skill_variations(skill):
        keyword = normalize_text(variation)

        pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"

        if re.search(pattern, normalized_text):
            return True

    return False


def detect_cv_skills(cv_text):
    """
    Mendeteksi seluruh skill yang dikenali dari CV,
    tanpa bergantung pada persyaratan lowongan.
    """
    detected_skills = []

    for canonical in SKILL_ALIASES:
        if skill_exists(canonical, cv_text):
            detected_skills.append(canonical)

    return detected_skills


# ==========================================
# 6. REMOVE DUPLICATE SKILLS
# ==========================================


def remove_duplicate_skills(skills):
    unique_skills = []
    seen_skills = set()

    for skill in skills:
        if not isinstance(skill, str):
            continue

        skill = skill.strip()

        if not skill:
            continue

        canonical = get_canonical_skill(skill)

        if canonical not in seen_skills:
            seen_skills.add(canonical)
            unique_skills.append(skill)

    return unique_skills


# ==========================================
# 7. MAIN SKILL MATCHER
# ==========================================


def match_skills(cv_text, job_analysis, required_weight=0.7):
    if not isinstance(job_analysis, dict):
        return {"error": "Hasil analisis lowongan tidak valid."}

    if "error" in job_analysis:
        return {"error": job_analysis["error"]}

    if not cv_text or not cv_text.strip():
        return {"error": "Teks CV kosong."}

    # Deteksi seluruh skill dari CV secara mandiri
    cv_skills = detect_cv_skills(cv_text)

    # Ambil skill dari hasil Job Analyzer
    required_skills = remove_duplicate_skills(job_analysis.get("required_skills", []))

    preferred_skills = remove_duplicate_skills(job_analysis.get("preferred_skills", []))

    # Hindari skill yang sama muncul di dua kategori
    required_canonical = {get_canonical_skill(skill) for skill in required_skills}

    preferred_skills = [
        skill
        for skill in preferred_skills
        if get_canonical_skill(skill) not in required_canonical
    ]

    # Cocokkan Required Skills
    matched_required = [
        skill for skill in required_skills if skill_exists(skill, cv_text)
    ]

    missing_required = [
        skill for skill in required_skills if skill not in matched_required
    ]

    # Cocokkan Preferred Skills
    matched_preferred = [
        skill for skill in preferred_skills if skill_exists(skill, cv_text)
    ]

    missing_preferred = [
        skill for skill in preferred_skills if skill not in matched_preferred
    ]

    # Hitung skor
    required_score = (
        len(matched_required) / len(required_skills) * 100 if required_skills else 0
    )

    preferred_score = (
        len(matched_preferred) / len(preferred_skills) * 100 if preferred_skills else 0
    )

    if not preferred_skills:
        match_score = required_score
    elif not required_skills:
        match_score = preferred_score
    else:
        match_score = required_score * required_weight + preferred_score * (
            1 - required_weight
        )

    # Skill yang cocok dengan lowongan
    matched_skills = matched_required + matched_preferred

    return {
        "match_score": round(match_score, 2),
        "required_score": round(required_score, 2),
        "preferred_score": round(preferred_score, 2),
        # Seluruh skill yang ditemukan di CV
        "cv_skills": cv_skills,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "missing_preferred": missing_preferred,
        "matched_skills": matched_skills,
        "missing_skills": missing_required + missing_preferred,
    }


# ==========================================
# 8. MATCH RECOMMENDATION
# ==========================================


def get_match_recommendation(match_score):
    if match_score >= 80:
        return (
            "Sangat sesuai. Kandidat memiliki sebagian besar " "skill yang dibutuhkan."
        )

    elif match_score >= 60:
        return (
            "Cukup sesuai. Kandidat memiliki beberapa skill utama, "
            "tetapi masih perlu mengembangkan kemampuan tertentu."
        )

    elif match_score >= 40:
        return (
            "Kesesuaian masih terbatas. Kandidat perlu meningkatkan "
            "beberapa skill yang dibutuhkan."
        )

    else:
        return (
            "Belum sesuai berdasarkan skill yang terdeteksi. "
            "Kandidat perlu mengembangkan beberapa skill "
            "yang dipersyaratkan."
        )
