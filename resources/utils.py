import logging
from pythonjsonlogger import jsonlogger
from .config import settings

logger = logging.getLogger('python-llm-service')
handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter('%(asctime)s %(levelname)s %(name)s %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(settings.LOG_LEVEL)
