from tools.cv_parser import extract_text_from_pdf
from agents.job_analyzer import analyze_job_description
from tools.experience_matcher import match_experiences

# 1. Read CV
with open("contoh_cv.pdf", "rb") as file:
    cv_text = extract_text_from_pdf(file)

if not cv_text:
    print("CV gagal dibaca.")
    exit()

# 2. Job Description
job_description = """
QA Manual Tester Intern

Responsibilities:
- Perform manual testing on web and mobile applications.
- Create and execute test cases.
- Identify and report software bugs.
- Perform functional and regression testing.
- Collaborate with developers.
- Prepare testing documentation.
"""

# 3. Analyze Job Description
print("Analyzing job description...")
job_analysis = analyze_job_description(job_description)

if "error" in job_analysis:
    print(job_analysis["error"])
    exit()

# 4. Analyze Experience
print("Analyzing candidate experience...")
result = match_experiences(cv_text, job_analysis)

if "error" in result:
    print(result["error"])
    exit()

# 5. Display Results
print("\n" + "=" * 65)
print("CAREERMATE AI - EXPERIENCE MATCHER")
print("=" * 65)

print("\nRelevant Experience Count:")
print(result.get("relevant_experience_count", 0))

print("\nExperience Summary:")
print(result.get("summary", "-"))

# 6. Experience Details
experiences = result.get("experiences", [])

print("\n" + "=" * 65)
print("EXPERIENCE DETAILS")
print("=" * 65)

if not experiences:
    print("Tidak ada pengalaman yang berhasil diidentifikasi.")
else:
    for index, experience in enumerate(experiences, start=1):
        print(f"\n{index}. {experience.get('position', '-')}")
        print(f"Category: {experience.get('category', '-')}")
        print(f"Organization: {experience.get('organization', '-')}")
        print(f"Description: {experience.get('description', '-')}")
        print(f"Relevance: {experience.get('relevance', '-')}")
        print(f"Reason: {experience.get('relevance_reason', 'Not provided by AI')}")
        print(f"Evidence: {experience.get('evidence', '-')}")

        print("Related Responsibilities:")
        responsibilities = experience.get("related_responsibilities", [])

        if responsibilities:
            for responsibility in responsibilities:
                print(f"- {responsibility}")
        else:
            print("- No related responsibility identified.")

        print("Missing Information:")
        missing = experience.get("missing_information", [])

        if missing:
            for item in missing:
                print(f"- {item}")
        else:
            print("- Not provided by AI.")

# 7. Improvement Suggestions
print("\n" + "=" * 65)
print("CV IMPROVEMENT SUGGESTIONS")
print("=" * 65)

suggestions = result.get("improvement_suggestions", [])

if suggestions:
    for index, suggestion in enumerate(suggestions, start=1):
        print(f"{index}. {suggestion}")
else:
    print("No improvement suggestions available.")

print("\n" + "=" * 65)
print("TEST COMPLETED")
print("=" * 65)
