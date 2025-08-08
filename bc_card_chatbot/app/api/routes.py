from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models import ChatMessage, ChatResponse, HealthResponse
from app.services import ChatService
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
chat_service = ChatService()


@router.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        await chat_service.initialize()
        logger.info("Chat service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize chat service: {e}")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(status="healthy")


@router.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Chat endpoint for BC Card queries"""
    try:
        response = await chat_service.chat(message)
        return response
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/documents/reindex")
async def reindex_documents(background_tasks: BackgroundTasks):
    """Reindex documents endpoint"""
    try:
        background_tasks.add_task(chat_service.process_documents)
        return {"message": "Document reindexing started in background"}
    except Exception as e:
        logger.error(f"Document reindexing error: {e}")
        raise HTTPException(status_code=500, detail="Failed to start document reindexing")


@router.get("/sessions/{session_id}")
async def get_session_info(session_id: str):
    """Get session information"""
    if session_id in chat_service.sessions:
        history_count = len(chat_service.sessions[session_id]["history"])
        return {"session_id": session_id, "message_count": history_count // 2}
    else:
        raise HTTPException(status_code=404, detail="Session not found")