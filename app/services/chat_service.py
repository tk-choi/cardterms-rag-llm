import uuid
import logging
from typing import Dict, Any
from app.core import OpenAIProvider, RAGPipeline
from app.schemas import QuestionRequest, AnswerResponse
from config.settings import settings

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self):
        self.llm_provider = OpenAIProvider(api_key=settings.openai_api_key)
        self.rag_pipeline = RAGPipeline()
        self.sessions: Dict[str, Any] = {}
    
    async def initialize(self):
        """Initialize the chat service"""
        await self.rag_pipeline.initialize_vector_store()
    
    async def process_documents(self):
        """Process and index documents"""
        await self.rag_pipeline.process_documents()
    
    async def chat(self, question_request: QuestionRequest) -> AnswerResponse:
        """Process a chat message and return response"""
        try:
            # Generate or use existing session ID
            session_id = question_request.session_id or str(uuid.uuid4())
            
            if session_id not in self.sessions:
                self.sessions[session_id] = {"history": []}
            
            # Retrieve relevant documents
            relevant_docs = await self.rag_pipeline.retrieve_relevant_docs(question_request.question)
            context, sources = await self.rag_pipeline.get_context_from_docs(relevant_docs)
            
            # Prepare messages for LLM
            system_prompt = self._create_system_prompt(context)
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question_request.question}
            ]
            
            # Add conversation history
            history = self.sessions[session_id]["history"]
            if history:
                # Add recent history (last 5 exchanges)
                recent_history = history[-10:]  # Last 5 user-assistant pairs
                messages[1:1] = recent_history
            
            # Generate response
            response = await self.llm_provider.generate_response(
                messages=messages,
                max_tokens=settings.max_tokens,
                temperature=settings.temperature
            )
            
            # Update session history
            self.sessions[session_id]["history"].extend([
                {"role": "user", "content": question_request.question},
                {"role": "assistant", "content": response}
            ])
            
            # Keep only recent history to prevent context overflow
            if len(self.sessions[session_id]["history"]) > 20:
                self.sessions[session_id]["history"] = self.sessions[session_id]["history"][-20:]
            
            return AnswerResponse(
                answer=response,
                sources=sources,
                session_id=session_id
            )
            
        except Exception as e:
            logger.error(f"Error processing chat message: {e}")
            return AnswerResponse(
                answer="",
                error="죄송합니다. 현재 서비스에 문제가 발생했습니다. 잠시 후 다시 시도해주세요.",
                sources=[],
                session_id=session_id or str(uuid.uuid4())
            )
    
    def _create_system_prompt(self, context: str) -> str:
        """Create system prompt with context"""
        return f"""당신은 BC카드의 이용약관과 서비스에 대해 도움을 주는 전문 상담사입니다.

다음은 BC카드 관련 문서에서 검색된 관련 정보입니다:

{context}

지침:
1. 위의 문서 정보를 바탕으로 정확하고 도움이 되는 답변을 제공하세요.
2. 문서에 없는 정보는 추측하지 마세요.
3. 불확실한 경우 고객센터 문의를 안내하세요.
4. 친절하고 전문적인 톤으로 답변하세요.
5. 한국어로 답변하세요.

만약 제공된 문서에서 답을 찾을 수 없다면, "제공된 문서에서 해당 정보를 찾을 수 없습니다. BC카드 고객센터(1588-8100)로 문의하시기 바랍니다."라고 안내하세요."""