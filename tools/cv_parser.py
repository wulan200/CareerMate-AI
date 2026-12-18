
import pymupdf


def extract_text_from_pdf(pdf_file):
    """
    Mengambil teks dari file CV berformat PDF.
    """

    try:
        document = pymupdf.open(
            stream=pdf_file.read(),
            filetype="pdf"
        )

        extracted_text = ""

        for page in document:
            extracted_text += page.get_text() + "\n"

        document.close()

        if not extracted_text.strip():
            return None

        return extracted_text.strip()

    except Exception as e:
        print(f"Error membaca PDF: {e}")
        return None
