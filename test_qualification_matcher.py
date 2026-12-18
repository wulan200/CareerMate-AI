
from tools.cv_parser import extract_text_from_pdf
from agents.job_analyzer import analyze_job_description
from tools.qualification_matcher import match_qualifications

# Ganti dengan file CV yang digunakan untuk pengujian
with open("contoh_cv.pdf", "rb") as file:
    cv_text = extract_text_from_pdf(file)

# Persyaratan pendidikan dari hasil Job Analyzer
job_analysis = {
    "education_experience": (
        "Active student or recent graduate in Informatics, "
        "Computer Science, Information Systems, or a related field."
    )
}

result = match_qualifications(cv_text, job_analysis)

print("\n" + "=" * 50)
print("HASIL QUALIFICATION MATCHER")
print("=" * 50)

print("Education Match:", result["education_match"])
print("Education Evidence:", result["education_evidence"])
print("Education Message:", result["education_message"])
print("Experience Status:", result["experience_status"])
print("Experience Message:", result["experience_message"])
