import os
import google.generativeai as genai
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    def __init__(self):
        self.provider = None
        self.google_key = os.getenv("GOOGLE_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")

        if self.google_key:
            self.provider = "google"
            genai.configure(api_key=self.google_key)
            self.model = genai.GenerativeModel('gemini-pro')
        elif self.openai_key:
            self.provider = "openai"
            self.client = OpenAI(api_key=self.openai_key)
        else:
            print("Warning: No API Keys found in .env (GOOGLE_API_KEY or OPENAI_API_KEY)")

    def generate_text(self, prompt: str) -> str:
        if not self.provider:
            return "Error: No LLM Provider configured. Please check .env"

        try:
            if self.provider == "google":
                response = self.model.generate_content(prompt)
                return response.text
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model="gpt-4.1-mini",  # or gpt-3.5-turbo
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.choices[0].message.content
        except Exception as e:
            return f"Error generating text: {str(e)}"

    def is_configured(self) -> bool:
        return self.provider is not None
