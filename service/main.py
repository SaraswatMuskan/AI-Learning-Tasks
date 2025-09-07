from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .agent_controller import api_router  # Add this import, adjust path as needed

app = FastAPI(title="LLM Policy Validator (Plugin-based)")

# ✅ Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (you can restrict later)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

# Simple root
@app.get("/")
def root():
    return {"service": "python-llm-service", "status": "running"}
