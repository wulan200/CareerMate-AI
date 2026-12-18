
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
import os

load_dotenv()

# ==========================================
# 1. STRUKTUR DATA HASIL ANALISIS
# ==========================================

class JobAnalysis(BaseModel):

    position: str = Field(
        description="Nama posisi pekerjaan"
    )

    company: str = Field(
        description="Nama perusahaan atau Tidak dicantumkan"
    )

    location: str = Field(
        description="Lokasi pekerjaan atau Tidak dicantumkan"
    )

    employment_type: str = Field(
        description="Jenis pekerjaan atau Tidak dicantumkan"
    )

    responsibilities: list[str] = Field(
        description="Daftar tanggung jawab pekerjaan"
    )

    hard_skills: list[str] = Field(
        description="Kemampuan teknis yang disebutkan dalam lowongan"
    )

    soft_skills: list[str] = Field(
        description="Kemampuan nonteknis yang disebutkan dalam lowongan"
    )

    education_experience: str = Field(
        description="Ringkasan persyaratan pendidikan dan pengalaman kerja. Jika tidak tersedia, isi dengan Tidak dicantumkan dalam lowongan."
    )

    required_skills: list[str] = Field(
        description="Skill dan kompetensi yang secara jelas diwajibkan"
    )

    preferred_skills: list[str] = Field(
        description="Skill dan kompetensi yang hanya menjadi nilai tambah"
    )

    summary: str = Field(
        description="Ringkasan kandidat yang dicari perusahaan"
    )

# ==========================================
# 2. FORMAT HASIL ANALISIS
# ==========================================

def format_job_analysis(data):

    return f"""
## 1. Informasi Posisi

- **Nama posisi:** {data.position}
- **Perusahaan:** {data.company}
- **Lokasi:** {data.location}
- **Jenis pekerjaan:** {data.employment_type}

## 2. Tanggung Jawab Pekerjaan

{format_list(data.responsibilities)}

## 3. Hard Skills

{format_list(data.hard_skills)}

## 4. Soft Skills

{format_list(data.soft_skills)}

## 5. Pendidikan dan Pengalaman
{data.education_experience}

## 6. Kualifikasi Wajib

{format_list(data.required_skills)}

## 7. Kualifikasi Tambahan

{format_list(data.preferred_skills)}

## 8. Ringkasan Lowongan

{data.summary}
"""

def format_list(items):

    if not items:
        return "- Tidak dicantumkan dalam lowongan"

    return "\n".join(f"- {item}" for item in items)

# ==========================================
# 3. ANALISIS JOB DESCRIPTION
# ==========================================

def analyze_job_description(job_description):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return {
            "error": "API Key Groq tidak ditemukan."
        }

    if not job_description or not job_description.strip():
        return {
            "error": "Job description kosong."
        }

    try:

        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0,
            api_key=api_key
        )

        structured_llm = llm.with_structured_output(
            JobAnalysis
        )

        prompt = f"""
Kamu adalah CareerMate AI, asisten karier
yang ahli menganalisis lowongan pekerjaan.

Analisis job description berikut:

<JOB_DESCRIPTION>
{job_description}
</JOB_DESCRIPTION>

TUGAS UTAMA:

Ekstrak informasi lowongan secara akurat
dan masukkan ke dalam struktur data yang tersedia.

ATURAN ANALISIS:

1. Gunakan hanya informasi yang tertulis
   dalam job description.

2. Jangan mengarang nama perusahaan, lokasi,
   gaji, pengalaman, atau persyaratan.

3. Pertahankan istilah skill sesuai konteks lowongan.

4. Pisahkan skill wajib dan skill tambahan
   berdasarkan kata-kata yang digunakan perusahaan.

5. Required skills hanya berisi kemampuan atau
   kualifikasi yang secara jelas diwajibkan.

6. Preferred skills hanya berisi kemampuan atau
   kualifikasi yang disebut sebagai nilai tambah,
   preferred, desirable, advantage, atau sejenisnya.

7. Jangan memasukkan skill tambahan ke dalam
   required skills.

8. Jangan menganggap suatu skill wajib hanya
   karena skill tersebut umum digunakan
   dalam profesi terkait.

9. Skill dapat berupa hard skills maupun soft skills,
   selama memang menjadi persyaratan lowongan.

10. Jangan memasukkan tanggung jawab pekerjaan
    sebagai skill kecuali terdapat kemampuan
    yang jelas dan dapat diidentifikasi.

11. Hindari duplikasi skill.

12. Jika suatu persyaratan tidak jelas kategorinya,
    jangan memaksakan klasifikasi.
    Masukkan hanya jika terdapat bukti yang cukup.

13. Jika informasi tidak tersedia, gunakan
    "Tidak dicantumkan dalam lowongan"
    untuk informasi berbentuk teks.

14. Untuk daftar yang tidak memiliki informasi,
    kembalikan daftar kosong.


15. Setiap item dalam required_skills dan preferred_skills harus berupa satu skill atau kompetensi yang spesifik, bukan kalimat persyaratan lengkap.

16. Pecah persyaratan yang mengandung beberapa skill menjadi beberapa item terpisah.

17. Contoh:
- "Familiarity with test cases, test scenarios, and bug reports" harus menjadi:
  ["test cases", "test scenarios", "bug reports"]

- "Strong problem-solving and communication skills" harus menjadi:
  ["problem-solving", "communication"]

- "Good analytical thinking and attention to detail" harus menjadi:
  ["analytical thinking", "attention to detail"]

18. Jangan memasukkan kata-kata seperti "basic knowledge of", "familiarity with", "understanding of", atau "experience in" ke dalam nama skill.

19. Pertahankan pemisahan required dan preferred berdasarkan persyaratan asli perusahaan. Jangan mengubah skill tambahan menjadi skill wajib.


PENTING:
Jangan menambahkan skill berdasarkan pengetahuan
umum tentang suatu profesi. Semua skill harus
memiliki dasar dari job description.

Hasil akan digunakan oleh sistem pencocokan CV,
sehingga klasifikasi required dan preferred
harus sangat akurat.
"""

        result = structured_llm.invoke(prompt)

        result_dict = result.model_dump()

        result_dict["analysis_text"] = format_job_analysis(
            result
        )

        return result_dict

    except Exception as e:

        return {
            "error": f"Gagal menganalisis lowongan: {str(e)}"
        }