from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.schemas import QuestionRequest, AnswerResponse, StatusResponse
from app.services import ChatService
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
chat_service = ChatService()


@router.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        # Debug: Check what model fields we have
        logger.info(f"QuestionRequest fields: {QuestionRequest.model_fields}")
        await chat_service.initialize()
        logger.info("Chat service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize chat service: {e}")


@router.get("/health", response_model=StatusResponse)
async def health_check():
    """Health check endpoint"""
    return StatusResponse(status="healthy")


@router.post("/chat", response_model=AnswerResponse)
async def chat_new(request: QuestionRequest):
    """NEW Chat endpoint for BC Card queries with question/answer format"""
    try:
        # Force complete type validation
        logger.info(f"NEW ENDPOINT - Received request: {request}")
        logger.info(f"NEW ENDPOINT - Question: {request.question}")
        logger.info(f"NEW ENDPOINT - Request type: {type(request)}")
        response = await chat_service.chat(request)
        logger.info(f"NEW ENDPOINT - Response: {response}")
        return response
    except Exception as e:
        logger.error(f"NEW ENDPOINT - Chat error: {e}")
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


@router.post("/test-chat")
async def test_chat(data: QuestionRequest):
    """Test endpoint to debug model"""
    logger.info(f"Received data: {data}")
    logger.info(f"Question: {data.question}")
    return {"received": data.question, "session": data.session_id}