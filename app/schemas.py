"""
Pydantic schemas for BC Card Chatbot API
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class QuestionRequest(BaseModel):
    """Request model for chat endpoint"""
    question: str = Field(..., description="User's question", min_length=1)
    session_id: Optional[str] = Field(None, description="Optional session ID")


class AnswerResponse(BaseModel):
    """Response model for chat endpoint"""
    answer: str = Field(..., description="Bot's answer")
    error: Optional[str] = Field(None, description="Error message if any")
    sources: List[str] = Field(default_factory=list, description="Source documents")
    session_id: str = Field(..., description="Session ID")


class StatusResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")