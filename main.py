from fastapi import FastAPI
from dotenv import load_dotenv
from .routers.extract import router as extract_router
from .routers.transform import router as transform_router

load_dotenv()

app = FastAPI(title="GuppShupp Memory & Personality API", version="0.1.0")

app.include_router(extract_router, prefix="/api")
app.include_router(transform_router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok"}
