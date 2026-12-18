
from tools.cv_parser import extract_text_from_pdf

# Masukkan lokasi file CV PDF untuk pengujian
cv_path = "contoh_cv.pdf"

try:
    with open(cv_path, "rb") as pdf_file:
        extracted_text = extract_text_from_pdf(pdf_file)

    if extracted_text:
        print("CV berhasil dibaca!")
        print("\nIsi CV:")
        print("-" * 50)
        print(extracted_text[:2000])
    else:
        print("Tidak ada teks yang berhasil diekstrak.")

except FileNotFoundError:
    print("File CV tidak ditemukan. Periksa nama dan lokasinya.")
