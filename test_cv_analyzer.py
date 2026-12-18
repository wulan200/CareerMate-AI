
from tools.cv_parser import extract_text_from_pdf
from agents.cv_analyzer import analyze_cv

# Lokasi file CV
cv_path = "contoh_cv.pdf"

try:
    # Membaca CV PDF
    with open(cv_path, "rb") as pdf_file:
        cv_text = extract_text_from_pdf(pdf_file)

    if cv_text:
        print("CV berhasil dibaca!")
        print("\nSedang menganalisis CV menggunakan AI...\n")

        # Menganalisis CV menggunakan Groq
        analysis_result = analyze_cv(cv_text)

        print("=" * 60)
        print("HASIL ANALISIS CAREERMATE AI")
        print("=" * 60)
        print(analysis_result)

    else:
        print("Teks CV tidak berhasil dibaca.")

except FileNotFoundError:
    print("File contoh_cv.pdf tidak ditemukan.")

except Exception as e:
    print(f"Terjadi kesalahan: {e}")
