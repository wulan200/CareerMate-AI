
from agents.job_analyzer import analyze_job_description
from tools.skill_matcher import (
    match_skills,
    get_match_recommendation
)


# CV dummy untuk pengujian
cv_text = """
Memiliki kemampuan komunikasi yang baik.
Memahami dasar SQL.
Memiliki pengalaman membuat test cases.
"""


# Lowongan QA Manual Tester
job_description = """
QA Manual Tester Intern

Requirements:
- Understanding of SDLC.
- Basic knowledge of software testing.
- Familiarity with test cases and bug reports.
- Good communication and problem-solving skills.

Preferred:
- Familiarity with Jira or Trello.
- Basic knowledge of SQL.
- Familiarity with Postman.
- Knowledge of Agile and Scrum.
"""


print("Menganalisis job description...")

job_analysis = analyze_job_description(job_description)

if "error" in job_analysis:
    print(job_analysis["error"])

else:
    print("\nMencocokkan skill CV dengan lowongan...")

    result = match_skills(cv_text, job_analysis)

    if "error" in result:
        print(result["error"])

    else:
        print("\n" + "=" * 50)
        print("HASIL PENGUJIAN SKILL MATCHER")
        print("=" * 50)

        print(f"\nMatch Score       : {result['match_score']}%")
        print(f"Required Score    : {result['required_score']}%")
        print(f"Preferred Score   : {result['preferred_score']}%")

        print("\nMatched Required:")
        print(result["matched_required"])

        print("\nMissing Required:")
        print(result["missing_required"])

        print("\nMatched Preferred:")
        print(result["matched_preferred"])

        print("\nMissing Preferred:")
        print(result["missing_preferred"])

        print("\nRekomendasi:")
        print(get_match_recommendation(result["match_score"]))
