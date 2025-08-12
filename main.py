import logging
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import router
from app.api.routes_v2 import router_v2
from config.settings import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Force complete schema regeneration
import time
app_id = str(int(time.time()))

app = FastAPI(
    title=f"BC Card Q&A Chatbot {app_id}",
    description="Question/Answer format RAG chatbot for BC Card services - FRESH INSTANCE",
    version="4.0.0",
    openapi_url=f"/openapi_{app_id}.json",
    docs_url=f"/docs_{app_id}",
    redoc_url=f"/redoc_{app_id}"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)
app.include_router(router_v2)  # Add V2 routes with fresh schema


@app.get("/")
async def root():
    return {"message": "BC Card Chatbot API is running", "version": "1.0.0"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=8000,  # Force port 8000 for consistency
        reload=True,
        log_level=settings.log_level.lower()
    )