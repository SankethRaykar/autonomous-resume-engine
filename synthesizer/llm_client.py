import os
from typing import Optional, Dict, Any

class LLMClient:
    """
    Unified LLM wrapper supporting Gemini, Groq, Mistral, OpenAI, or Heuristic fallback.
    Supports dynamic runtime API key injection from UI or environment.
    """
    def __init__(self, provider: Optional[str] = None, api_key: Optional[str] = None):
        self.provider = (provider or os.getenv("LLM_PROVIDER", "")).lower()
        self.gemini_key = api_key if self.provider == "gemini" else (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"))
        self.groq_key = api_key if self.provider == "groq" else os.getenv("GROQ_API_KEY")
        self.openai_key = api_key if self.provider == "openai" else os.getenv("OPENAI_API_KEY")
        self.mistral_key = api_key if self.provider == "mistral" else os.getenv("MISTRAL_API_KEY")

        if not self.provider:
            if self.gemini_key:
                self.provider = "gemini"
            elif self.groq_key:
                self.provider = "groq"
            elif self.openai_key:
                self.provider = "openai"
            elif self.mistral_key:
                self.provider = "mistral"
            else:
                self.provider = "heuristic"

    def is_available(self) -> bool:
        """Returns True if a real LLM provider with API key is available."""
        if self.provider == "gemini" and self.gemini_key:
            return True
        if self.provider == "groq" and self.groq_key:
            return True
        if self.provider == "openai" and self.openai_key:
            return True
        if self.provider == "mistral" and self.mistral_key:
            return True
        return False

    def complete(self, prompt: str, system_prompt: Optional[str] = None) -> Optional[str]:
        """Calls available LLM or returns None for fallback."""
        if self.provider == "gemini" and self.gemini_key:
            try:
                import requests
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_key}"
                payload = {
                    "contents": [{
                        "parts": [{"text": (f"System: {system_prompt}\n\n" if system_prompt else "") + prompt}]
                    }],
                    "generationConfig": {
                        "temperature": 0.2
                    }
                }
                res = requests.post(url, json=payload, timeout=25)
                if res.status_code == 200:
                    data = res.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            return parts[0].get("text", "")
            except Exception:
                pass

        elif self.provider == "groq" and self.groq_key:
            try:
                from groq import Groq
                client = Groq(api_key=self.groq_key)
                resp = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": system_prompt or "You are an expert ATS resume optimizer."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.2
                )
                return resp.choices[0].message.content
            except Exception:
                pass

        elif self.provider == "openai" and self.openai_key:
            try:
                import requests
                headers = {"Authorization": f"Bearer {self.openai_key}"}
                payload = {
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "system", "content": system_prompt or "You are an expert ATS resume optimizer."},
                        {"role": "user", "content": prompt}
                    ]
                }
                res = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=20)
                if res.status_code == 200:
                    return res.json()["choices"][0]["message"]["content"]
            except Exception:
                pass

        elif self.provider == "mistral" and self.mistral_key:
            try:
                import requests
                headers = {
                    "Authorization": f"Bearer {self.mistral_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": "mistral-small-latest",
                    "messages": [
                        {"role": "system", "content": system_prompt or "You are an expert ATS resume optimizer."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.2
                }
                res = requests.post("https://api.mistral.ai/v1/chat/completions", headers=headers, json=payload, timeout=20)
                if res.status_code == 200:
                    return res.json()["choices"][0]["message"]["content"]
            except Exception:
                pass

        return None
