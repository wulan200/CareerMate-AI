import os
from typing import Literal

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

load_dotenv()


# ==========================================
# 1. EXPERIENCE ITEM SCHEMA
# ==========================================


class ExperienceItem(BaseModel):
    category: Literal[
        "Work Experience",
        "Internship",
        "Organizational Experience",
        "Project Experience",
        "Academic Experience",
    ]

    position: str
    organization: str
    description: str

    related_responsibilities: list[str] | None = Field(default=None)

    relevance: Literal["High", "Medium", "Low", "Not Relevant"]

    relevance_reason: str
    evidence: str

    missing_information: list[str] | None = Field(default=None)


# ==========================================
# 2. EXPERIENCE ANALYSIS SCHEMA
# ==========================================


class ExperienceAnalysis(BaseModel):
    experiences: list[ExperienceItem] = Field(default_factory=list)

    relevant_experience_count: int = 0

    summary: str = ""

    improvement_suggestions: list[str] = Field(default_factory=list)


# ==========================================
# 3. MAIN EXPERIENCE MATCHER
# ==========================================


def match_experiences(cv_text, job_analysis):

    if not cv_text or not cv_text.strip():
        return {"error": "Teks CV kosong."}

    if not isinstance(job_analysis, dict):
        return {"error": "Hasil analisis lowongan tidak valid."}

    if "error" in job_analysis:
        return {"error": job_analysis["error"]}

    responsibilities = job_analysis.get("responsibilities", [])

    if not responsibilities:
        return {
            "experiences": [],
            "relevant_experience_count": 0,
            "summary": "Tanggung jawab pekerjaan tidak tersedia.",
            "improvement_suggestions": [],
            "analysis_text": "",
        }

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return {"error": "GROQ_API_KEY tidak ditemukan. Periksa file .env."}

    try:

        # ==========================================
        # 4. INITIALIZE LLM
        # ==========================================

        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0,
            api_key=api_key,
        )

        structured_llm = llm.with_structured_output(ExperienceAnalysis)

        # ==========================================
        # 5. PROMPT
        # ==========================================

        prompt = f"""
You are an expert recruitment analyst.

Analyze the candidate's experiences based strictly
on the CV and compare them with the job responsibilities.

JOB RESPONSIBILITIES:
{responsibilities}

CANDIDATE CV:
{cv_text}

STRICT RULES:

1. Identify all actual experiences explicitly written in the CV.

2. Classify each experience correctly:
   Work Experience, Internship, Organizational Experience,
   Project Experience, or Academic Experience.

3. Never classify organizational experience as professional
   employment.

4. Never invent duties, achievements, dates, tools,
   or activities that are not explicitly stated.

5. Do not assume responsibilities from position titles.

6. If a role has no described duties, explicitly explain
   that the CV does not provide responsibility details.

7. Evaluate relevance using actual evidence:
   High = strong relevant evidence.
   Medium = some relevant evidence.
   Low = indirect or limited relevance.
   Not Relevant = no relevant evidence.

8. Every experience must contain all schema fields.

9. relevance_reason must explain the rating.

10. evidence must identify actual CV information.

11. missing_information should identify missing duties,
    tools, achievements, dates, or measurable results.

12. improvement_suggestions must provide practical CV
    improvements based on identified gaps.

13. Never recommend fabricating experience.

14. relevant_experience_count counts only High and Medium.

15. Do not omit experiences just because they are unrelated.

16. NEVER classify education history or student status as experience.

    The following must NOT be included in the experiences list:
    - Siswa / Student
    - Mahasiswa / University Student
    - School or university names
    - Degree names or study programs
    - Education levels
    - Education history

17. Academic Experience is allowed ONLY when the CV explicitly
    describes an actual academic project, research, practical
    assignment, or academic activity with identifiable tasks.

18. Organizational and committee roles explicitly listed
    in the CV must still be included, even when unrelated to the job.

19. Never infer responsibilities from organizational titles.
    If no duties are described, state that the CV lacks details.

20. Do not duplicate the same experience under different categories.

21. If no actual experience is found, return an empty list.

22. Write summary and improvement_suggestions in Indonesian.

23. Always return improvement_suggestions as an ARRAY
    OF STRINGS, not a single paragraph.
"""

        # ==========================================
        # 6. RUN ANALYSIS
        # ==========================================

        result = structured_llm.invoke(prompt)

        data = result.model_dump()

        experiences = data.get("experiences", [])

        # ==========================================
        # 7. NORMALIZE EXPERIENCES
        # ==========================================

        normalized_experiences = []

        for experience in experiences:

            normalized_experiences.append(
                {
                    "category": experience.get(
                        "category",
                        "Organizational Experience",
                    ),
                    "position": experience.get("position") or "",
                    "organization": experience.get("organization") or "",
                    "description": experience.get("description") or "",
                    "related_responsibilities": (
                        experience.get("related_responsibilities") or []
                    ),
                    "relevance": experience.get(
                        "relevance",
                        "Not Relevant",
                    ),
                    "relevance_reason": (experience.get("relevance_reason") or ""),
                    "evidence": experience.get("evidence") or "",
                    "missing_information": (
                        experience.get("missing_information") or []
                    ),
                }
            )

        # ==========================================
        # 8. COUNT RELEVANT EXPERIENCES
        # ==========================================

        relevant_count = sum(
            1
            for experience in normalized_experiences
            if experience["relevance"] in ["High", "Medium"]
        )

        # ==========================================
        # 9. IMPROVEMENT SUGGESTIONS
        # ==========================================

        suggestions = data.get("improvement_suggestions", [])

        if isinstance(suggestions, str):
            suggestions = [suggestions] if suggestions.strip() else []

        if not suggestions and normalized_experiences:
            suggestions = [
                "Tambahkan deskripsi tanggung jawab konkret pada setiap pengalaman.",
                "Jelaskan tools atau teknologi yang benar-benar digunakan.",
                "Tambahkan hasil atau pencapaian yang dapat dibuktikan.",
            ]

        # ==========================================
        # 10. BUILD EXPERIENCE REPORT
        # ==========================================

        analysis_text = ""

        for index, experience in enumerate(
            normalized_experiences,
            start=1,
        ):

            analysis_text += f"""
### {index}. {experience['position']}

- **Category:** {experience['category']}
- **Organization:** {experience['organization']}
- **Description:** {experience['description']}
- **Relevance:** {experience['relevance']}
- **Reason:** {experience['relevance_reason']}
- **Evidence:** {experience['evidence']}

**Related Responsibilities:**
"""

            if experience["related_responsibilities"]:
                for responsibility in experience["related_responsibilities"]:
                    analysis_text += f"- {responsibility}\n"
            else:
                analysis_text += (
                    "- Belum ada tanggung jawab relevan yang teridentifikasi.\n"
                )

            analysis_text += "\n**Missing Information:**\n"

            if experience["missing_information"]:
                for item in experience["missing_information"]:
                    analysis_text += f"- {item}\n"
            else:
                analysis_text += "- Tidak ada informasi tambahan.\n"

        # ==========================================
        # 11. RETURN RESULT
        # ==========================================

        return {
            "experiences": normalized_experiences,
            "relevant_experience_count": relevant_count,
            "summary": data.get("summary", ""),
            "improvement_suggestions": suggestions,
            "analysis_text": analysis_text,
        }

    except Exception as e:

        return {"error": f"Gagal menganalisis pengalaman: {str(e)}"}
