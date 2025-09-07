from abc import ABC, abstractmethod

class BaseLLM(ABC):
    @abstractmethod
    def analyze(self, prompt: str):
        pass
    