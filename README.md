# BC Card 챗봇 시스템

Python, FastAPI, OpenAI GPT API를 사용한 BC Card 약관 서비스를 위한 RAG 기반 챗봇 시스템입니다.

## 주요 기능

- **REST API 서버**: 클라이언트 통신을 위한 FastAPI 기반 API
- **RAG 아키텍처**: 정확한 답변을 위한 검색 증강 생성(Retrieval-Augmented Generation)
- **OpenAI 통합**: GPT-3.5/4 통합 및 로컬 LLM으로의 쉬운 마이그레이션 경로
- **문서 처리**: 자동 마크다운 문서 처리 및 벡터화
- **세션 관리**: 대화 기록 추적
- **확장 가능한 설계**: 쉬운 프로바이더 전환을 위한 추상 LLM 인터페이스

## 프로젝트 구조

```
cardterms-rag-llm/
├── app/
│   ├── api/                 # FastAPI 라우트 및 엔드포인트
│   ├── core/                # 핵심 비즈니스 로직 (RAG, LLM 인터페이스)
│   ├── schemas.py           # Pydantic 모델
│   ├── services/            # 서비스 레이어
│   └── utils/               # 유틸리티 함수
├── config/                  # 설정 관리
├── documents/
│   └── bc_card/            # BC Card 문서 디렉토리 (BC카드.md 파일들 위치)
├── scripts/                # 설정 및 유틸리티 스크립트
├── data/                   # 벡터 데이터베이스 저장소
└── main.py                 # 서버 시작점
```

## 설치 및 실행 가이드

### 1. 프로젝트 클론 및 가상환경 설정

```bash
# 프로젝트 클론
git clone <repository-url>
cd cardterms-rag-llm

# 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt
```

### 2. 환경 변수 설정

```bash
# 환경 변수 템플릿 복사
copy .env.example .env    # Windows
cp .env.example .env      # macOS/Linux
```

`.env` 파일을 편집하여 OpenAI API 키를 추가하세요:

```bash
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
VECTOR_DB_PATH=./data/vectorstore
DOCUMENTS_PATH=./documents
LOG_LEVEL=INFO
API_HOST=0.0.0.0
API_PORT=8000
```

### 3. 문서 추가
BC Card 관련 마크다운 파일들을 `documents/bc_card/` 디렉토리에 추가하세요.
- 현재 포함된 문서: `BC카드(신용카드 업무처리 안내).md`, `BC카드(카드이용안내).md`

### 4. 시스템 초기화

```bash
# 설정 스크립트 실행하여 문서 처리
python scripts/setup.py
```

이 명령어는 다음 작업을 수행합니다:
- 벡터 데이터베이스 초기화
- BC Card 문서들을 청크 단위로 분할
- 문서들을 벡터 임베딩으로 변환하여 ChromaDB에 저장

### 5. 서버 시작

```bash
# FastAPI 서버 시작
python main.py
```

서버가 성공적으로 시작되면 다음 메시지가 표시됩니다:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

API는 `http://localhost:8000`에서 사용할 수 있습니다.

### 6. API 테스트

서버가 실행 중일 때 다음 방법으로 테스트할 수 있습니다:

**방법 1: curl 사용**
```bash
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "BC카드 연회비는 얼마인가요?"}'
```

**방법 2: 브라우저에서 API 문서 확인**
- http://localhost:8000/docs (Swagger UI)
- http://localhost:8000/redoc (ReDoc)

## API 엔드포인트

### 헬스 체크
- **GET** `/health` - 시스템 상태 확인

### 채팅
- **POST** `/chat` - 채팅 메시지 전송
  ```json
  {
    "question": "BC카드 연회비는 얼마인가요?",
    "session_id": "optional-session-id"
  }
  ```

### 문서 관리
- **POST** `/documents/reindex` - 문서 재색인

### 세션 관리
- **GET** `/sessions/{session_id}` - 세션 정보 조회

## 트러블슈팅

### 자주 발생하는 문제들

**1. OpenAI API 키 오류**
```
Error: Incorrect API key provided
```
- `.env` 파일에 올바른 OpenAI API 키가 설정되었는지 확인
- API 키가 `sk-`로 시작하는지 확인
- OpenAI 계정에 잔액이 있는지 확인

**2. 포트 사용 중 오류**
```
Error: Port 8000 is already in use
```
- 다른 프로세스가 8000 포트를 사용 중일 때 발생
- 해결 방법:
  ```bash
  # Windows에서 포트 사용 프로세스 확인
  netstat -ano | findstr :8000
  
  # 프로세스 종료 (PID 확인 후)
  taskkill /PID <PID> /F
  ```

**3. 모듈 없음 오류**
```
ModuleNotFoundError: No module named 'xxx'
```
- 가상환경이 활성화되었는지 확인
- 의존성 재설치: `pip install -r requirements.txt`

**4. 문서 처리 오류**
```
No documents found to process
```
- `documents/bc_card/` 디렉토리에 `.md` 파일이 있는지 확인
- 파일 인코딩이 UTF-8인지 확인

## 개발 가이드

### 새 기능 추가하기
1. **모델**: `app/schemas.py`에 Pydantic 모델 추가
2. **라우트**: `app/api/routes.py`에 API 엔드포인트 추가
3. **서비스**: `app/services/`에 비즈니스 로직 추가
4. **핵심 기능**: `app/core/`에 핵심 기능 추가

### 로컬 LLM 전환
시스템은 추상 `LLMInterface`를 사용하여 OpenAI에서 로컬 LLM으로 쉽게 전환할 수 있습니다:

```python
# app/core/llm_interface.py 예시
class LocalLLMProvider(LLMInterface):
    def __init__(self, model_path: str):
        # 로컬 모델 초기화 (예: Ollama, llama.cpp 등)
        pass
    
    async def generate_response(self, messages, **kwargs):
        # 로컬 추론 구현
        pass
```

## 설정 옵션

`config/settings.py`의 주요 설정:

- `chunk_size`: RAG용 문서 청크 크기 (기본값: 1000)
- `chunk_overlap`: 컨텍스트 보존을 위한 청크 겹침 (기본값: 200)
- `max_tokens`: 최대 응답 토큰 수 (기본값: 4000)
- `temperature`: LLM 응답 창의성 (기본값: 0.7)

## 로그 및 모니터링

시스템은 구조화된 로깅을 사용합니다. 다음 항목들을 확인할 수 있습니다:
- 문서 처리 상태
- 쿼리 처리
- 오류 추적
- 성능 메트릭

## 보안 고려사항

- API 키를 환경 변수에 저장
- 프로덕션용 CORS 적절히 설정
- 프로덕션 배포시 Rate Limiting 추가
- 사용자 입력 검증 및 새니타이징