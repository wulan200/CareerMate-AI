import re

# ==========================================
# 1. EDUCATION KEYWORDS
# ==========================================

EDUCATION_ALIASES = {
    "informatics": ["informatics", "informatika"],
    "computer science": ["computer science", "ilmu komputer"],
    "information systems": ["information systems", "sistem informasi"],
    "information technology": ["information technology", "teknologi informasi"],
}

# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================


def normalize_text(text):
    text = str(text).lower()
    text = re.sub(r"[-_–—]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ==========================================
# 3. EDUCATION FIELD DETECTION
# ==========================================


def find_education_match(cv_text, requirement):
    cv_normalized = normalize_text(cv_text)
    requirement_normalized = normalize_text(requirement)

    accepted_fields = []

    for standard, aliases in EDUCATION_ALIASES.items():
        if any(normalize_text(alias) in requirement_normalized for alias in aliases):
            accepted_fields.extend(aliases)

    if not accepted_fields:
        return {
            "matched": None,
            "evidence": [],
            "message": (
                "Bidang pendidikan dalam persyaratan "
                "belum dapat dikenali secara otomatis."
            ),
        }

    matched_fields = [
        field
        for field in accepted_fields
        if re.search(
            r"(?<!\w)" + re.escape(normalize_text(field)) + r"(?!\w)",
            cv_normalized,
        )
    ]

    if matched_fields:
        return {
            "matched": True,
            "evidence": matched_fields,
            "message": (
                "Bidang pendidikan kandidat sesuai "
                "dengan salah satu bidang yang diterima."
            ),
        }

    return {
        "matched": False,
        "evidence": [],
        "message": ("Bidang pendidikan yang sesuai belum ditemukan dalam CV."),
    }


# ==========================================
# 4. EDUCATION STATUS DETECTION
# ==========================================


def check_education_status(cv_text, requirement):
    cv_normalized = normalize_text(cv_text)
    requirement_normalized = normalize_text(requirement)

    # Deteksi persyaratan mahasiswa aktif
    requires_active_student = any(
        keyword in requirement_normalized
        for keyword in [
            "active student",
            "active undergraduate student",
            "undergraduate student",
            "currently enrolled",
            "currently studying",
            "mahasiswa aktif",
            "masih berkuliah",
        ]
    )

    # Deteksi persyaratan lulusan baru
    requires_recent_graduate = any(
        keyword in requirement_normalized
        for keyword in [
            "recent graduate",
            "fresh graduate",
            "new graduate",
            "lulusan baru",
            "freshgraduate",
        ]
    )

    if not requires_active_student and not requires_recent_graduate:
        return {
            "matched": True,
            "message": ("Tidak ada persyaratan status mahasiswa " "atau lulusan baru."),
        }

    # Pola status mahasiswa aktif
    active_student_patterns = [
        r"\bmahasiswa\b",
        r"\bundergraduate student\b",
        r"\bactive undergraduate\b",
        r"\bactive student\b",
        r"\bcurrently enrolled\b",
        r"\bcurrently studying\b",
        r"\bsedang menempuh\b",
        r"\bstudying at\b",
        r"\b\d{4}\s+(?:sekarang|present|current)\b",
    ]

    # Pola status lulusan baru
    recent_graduate_patterns = [
        r"\bfresh graduate\b",
        r"\brecent graduate\b",
        r"\bnew graduate\b",
        r"\blulusan baru\b",
    ]

    active_student_found = any(
        re.search(pattern, cv_normalized) for pattern in active_student_patterns
    )

    recent_graduate_found = any(
        re.search(pattern, cv_normalized) for pattern in recent_graduate_patterns
    )

    # Persyaratan "mahasiswa aktif ATAU lulusan baru"
    # cukup dipenuhi salah satu status yang terdeteksi.
    if requires_active_student and active_student_found:
        return {
            "matched": True,
            "message": "Status mahasiswa aktif terdeteksi.",
        }

    if requires_recent_graduate and recent_graduate_found:
        return {
            "matched": True,
            "message": "Status lulusan baru terdeteksi.",
        }

    return {
        "matched": None,
        "message": (
            "Status mahasiswa aktif atau lulusan baru "
            "belum dapat diverifikasi berdasarkan informasi CV."
        ),
    }


# ==========================================
# 5. MAIN QUALIFICATION MATCHER
# ==========================================


def match_qualifications(cv_text, job_analysis):

    if not cv_text or not cv_text.strip():
        return {"error": "Teks CV kosong."}

    if not isinstance(job_analysis, dict):
        return {"error": "Hasil analisis lowongan tidak valid."}

    if "error" in job_analysis:
        return {"error": job_analysis["error"]}

    education_requirement = job_analysis.get("education_experience", "")

    if not education_requirement:
        return {
            "education_match": None,
            "education_evidence": [],
            "education_message": (
                "Persyaratan pendidikan tidak dicantumkan dalam lowongan."
            ),
            "education_requirement": "",
            "experience_status": "not_verified",
            "experience_message": ("Informasi pengalaman belum dapat dinilai."),
        }

    # Periksa bidang pendidikan
    education_result = find_education_match(
        cv_text,
        education_requirement,
    )

    # Periksa status mahasiswa atau lulusan baru
    status_result = check_education_status(
        cv_text,
        education_requirement,
    )

    field_match = education_result["matched"]
    status_match = status_result["matched"]

    # Gabungkan hasil penilaian
    if field_match is False or status_match is False:
        final_match = False

    elif field_match is True and status_match is True:
        final_match = True

    else:
        final_match = None

    education_message = " ".join(
        [
            education_result["message"],
            status_result["message"],
        ]
    )

    return {
        "education_match": final_match,
        "education_evidence": education_result["evidence"],
        "education_message": education_message,
        "education_requirement": education_requirement,
        "experience_status": "not_verified",
        "experience_message": (
            "Pengalaman kerja perlu diperiksa berdasarkan "
            "riwayat pengalaman yang tercantum dalam CV."
        ),
    }
