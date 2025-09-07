import requests
import json
from resources.utils import logger
from .base_llm import BaseLLM
from resources.config import settings


class OllamaLLM(BaseLLM):
    def __init__(self, model="llama3.2:3b", url: str = None, timeout: int = 220):
        self.model = model
        self.url = url or settings.OLLAMA_URL
        self.timeout = timeout

    def ping(self) -> bool:
        try:
            r = requests.get(self.url.replace('/api/chat', ''))
            return r.status_code == 200
        except Exception:
            return False

    def analyze(self, prompt: str):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a strict compliance validator."},
                {"role": "user", "content": prompt}
            ],
            "stream": False
        }

        try:
            r = requests.post(self.url, json=payload, timeout=self.timeout)
            if r.status_code != 200:
                return {
                    "status": "error",
                    "message": f"Ollama returned {r.status_code}",
                    "details": {"body": r.text}
                }

            obj = r.json()
            content = obj.get("message", {}).get("content") or obj.get("message")

            if isinstance(content, str):
                try:
                    return json.loads(content)
                except Exception:
                    return {"status": "inconclusive", "message": content}
            return content
        except Exception as ex:
            return {
                "status": "error",
                "message": "Ollama request failed",
                "details": {"error": str(ex)}
            }
        
        
