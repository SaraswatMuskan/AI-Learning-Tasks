from abc import ABC, abstractmethod
from typing import Dict

class BaseAgent(ABC):
    @abstractmethod
    def validate(self, form_json: str, image_bytes: bytes) -> Dict:
        """Return dict with keys: status, message, details(optional)"""
        pass