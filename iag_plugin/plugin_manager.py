from typing import Dict
from agents.base_agent import BaseAgent
from agents.sample_submission import SampleSubmissionValidation
from resources.config import settings
from resources.utils import logger

class PluginManager:
    def __init__(self):
        # Map name -> instance
        self.agents: Dict[str, BaseAgent] = {}
        self.load_agents()
        self.active_plugin_name = settings.ACTIVE_AGENT
        logger.info(f'Agent plugin class name: {self.active_plugin_name}')

    def load_agents(self):  
        # instantiate all agents (could be dynamic discovery)
        logger.info('Loading agents...')
        self.agents['sample_submission'] = SampleSubmissionValidation()
        logger.info(f'Loaded agents: {list(self.agents.keys())}')

    def get_agent(self, name: str) -> BaseAgent:
        logger.info(f"Getting agent: {name}")
        agent = self.agents.get(name)
        if not agent:
            raise ValueError(f"Agent '{name}' not found")
        return agent

    def list_agents(self):
        return list(self.agents.keys())

    def check_backend(self) -> bool:
        # Basic check: if LLM plugin is reachable (only for ollama right now)
        try:
            from llm_task.llm_model_selector.ollama_llm import OllamaLLM
            llm = OllamaLLM()
            return llm.ping()
        except Exception:
            return False

pm = PluginManager()