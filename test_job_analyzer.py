
from agents.job_analyzer import analyze_job_description
import json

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

result = analyze_job_description(job_description)

if "error" in result:
    print(result["error"])

else:
    print("JOB ANALYZER BERHASIL!")
    print("\nREQUIRED SKILLS:")
    print(json.dumps(
        result["required_skills"],
        indent=4,
        ensure_ascii=False
    ))

    print("\nPREFERRED SKILLS:")
    print(json.dumps(
        result["preferred_skills"],
        indent=4,
        ensure_ascii=False
    ))

    print("\nANALISIS LOWONGAN:")
    print(result["analysis_text"])