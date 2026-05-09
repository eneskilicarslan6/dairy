import os
import json
from google import genai
from ai_engine.prompts import ACTIVITY_ANALYSIS_PROMPT, DAILY_REPORT_PROMPT, DIARY_ANALYSIS_PROMPT

class DAiryAnalyzer:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
        else:
            self.client = None

    def _ensure_configured(self):
        if not self.client:
            raise Exception("Gemini API Key bulunamadı! Lütfen .env dosyasını kontrol edin.")

    def analyze_activity(self, user_input: str) -> dict:
        self._ensure_configured()
        prompt = ACTIVITY_ANALYSIS_PROMPT.format(user_input=user_input)
        
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            clean_text = response.text.replace("```json", "").replace("```", "").strip()
            result = json.loads(clean_text)
            return {
                "category": result.get("category", "Bilinmeyen"),
                "productivity_score": int(result.get("productivity_score", 5)),
                "ai_comment": result.get("ai_comment", "Devam et, güzel gidiyorsun!")
            }
        except Exception as e:
            print(f"Hata oluştu: {e}")
            return {
                "category": "Hata",
                "productivity_score": 5,
                "ai_comment": "API bağlantısında bir sorun oldu veya JSON çözümlenemedi."
            }

    def generate_daily_report(self, todays_diary_text: str) -> str:
        self._ensure_configured()
        if not todays_diary_text or len(todays_diary_text.strip()) < 5:
            return "Bugün günlüğüne pek bir şey yazmamışsın. Yarın yeni bir başlangıç için harika bir gün!"
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=DAILY_REPORT_PROMPT.format(diary_text=todays_diary_text),
            )
            return response.text.strip()
        except Exception as e:
            return f"Gün sonu raporu oluşturulurken hata meydana geldi: {e}"

    def analyze_specific_diary(self, diary_text: str) -> str:
        self._ensure_configured()
        if not diary_text or len(diary_text.strip()) < 5:
            return "Günlük içeriği analiz için çok kısa."
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=DIARY_ANALYSIS_PROMPT.format(diary_text=diary_text)
            )
            return response.text.strip()
        except:
            return "Analiz yapılırken hata oluştu."
