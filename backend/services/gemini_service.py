from google import genai
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

class GeminiService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        # Initialize the new client with explicit v1 version
        self.client = genai.Client(
            api_key=api_key,
            http_options={'api_version': 'v1'}
        )
        self.model_id = "gemini-2.0-flash"

    def _generate_content(self, prompt: str) -> str:
        """Synchronous call to Gemini API (will be run in a thread)."""
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt
        )
        return response.text

    async def generate_mini_resume(self, content_text: str):
        prompt = f"""
        Tolong buatkan mini resume dari materi perkuliahan berikut.
        Mini resume harus mencakup:
        1. Judul Materi
        2. Poin-poin Utama (Bullet points)
        3. Penjelasan Singkat untuk setiap poin
        4. Kesimpulan Akhir

        Gunakan bahasa Indonesia yang profesional namun mudah dimengerti.

        Materi:
        {content_text}
        """
        return await asyncio.to_thread(self._generate_content, prompt)

    async def chat_with_material(self, material_context: str, user_query: str):
        prompt = f"""
        Anda adalah asisten akademik AI. Gunakan materi berikut sebagai konteks untuk menjawab pertanyaan mahasiswa.
        Jika jawaban tidak ada di materi, katakan bahwa informasi tersebut tidak tersedia di materi namun berikan penjelasan umum yang relevan.

        Konteks Materi:
        {material_context}

        Pertanyaan Mahasiswa:
        {user_query}
        """
        return await asyncio.to_thread(self._generate_content, prompt)
