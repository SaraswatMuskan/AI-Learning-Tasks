from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from iag_plugin.plugin_manager import PluginManager
from resources.utils import logger
import json

api_router = APIRouter()
pm = PluginManager()

@api_router.post("/invoke/", status_code=200)
async def invoke(agent: str = Form(...), form: str = Form(...), screenshot: UploadFile = File(...)):
    logger.info(f"Invoking agent: {agent}")
    # validate JSON
    # try:
    #     parsed_form = json.loads(form)
    # except json.JSONDecodeError:
    #     raise HTTPException(status_code=400, detail="Form must be valid JSON")
    
    # Extract password policy response fields for validation
    # try:
        #items = parsed_form.get("items", [])
        # if not items or "responseFields" not in items[0]:
        #     raise HTTPException(status_code=400, detail="Missing response fields in payload")

        # response_fields = items[0]["responseFields"]
        # logger.debug(f"Response fields: {response_fields}")
    # except Exception:
    #     raise HTTPException(status_code=400, detail="Invalid payload structure")

    image_bytes = await screenshot.read()
    logger.info("Image bytes read successfully")
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Screenshot is empty")

    try:
        # get specific agent from plugin manager
        agent_instance = pm.get_agent(agent)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    try:
        logger.info("Calling agent validate method with form json as : %s",form)
        result = agent_instance.validate(form, image_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {e}")

    # Ensure final response shape
    if not isinstance(result, dict) or 'status' not in result:
        raise HTTPException(status_code=500, detail="Agent returned invalid response")

    return result

@api_router.get("/health")
def health():
    backend = pm.active_plugin_name
    ok = pm.check_backend()
    return {"status": "ok" if ok else "degraded", "active_agent": backend}

@api_router.get("/agents")
def list_agents():
    return {"agents": pm.list_agents()}