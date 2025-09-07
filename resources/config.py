import os

class Settings:
    LLM_PLUGIN = os.getenv('LLM_PLUGIN', 'ollama')
    OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434/api/chat')
    ACTIVE_AGENT = os.getenv('ACTIVE_AGENT', 'sample_submission')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

settings = Settings()