
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import os

# Membaca API Key dari file .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("API Key tidak ditemukan. Periksa file .env.")
else:
    try:
        # Membuat koneksi ke model AI Groq
        llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0,
            api_key=api_key
        )

        # Mengirim pesan percobaan
        response = llm.invoke("Perkenalkan dirimu secara singkat.")

        print("Koneksi Groq berhasil!")
        print("\nRespons AI:")
        print(response.content)

    except Exception as e:
        print("Koneksi gagal.")
        print("Detail error:", e)
