# RAG 기반 에세이 첨삭 앱

NextJS + FastAPI + Weaviate를 사용한 AI 에세이 첨삭 서비스입니다.

## 🚀 로컬 실행 방법

### ⚠️ 사전 준비사항

1. **Docker Desktop 설치 및 실행** ⭐ 가장 중요!
   - https://www.docker.com/products/docker-desktop/ 에서 설치
   - 설치 후 Docker Desktop을 실행하고 완전히 시작될 때까지 대기
   - 작업표시줄에 Docker 고래 아이콘이 보이면 준비 완료

2. **필수 요구사항**
   - Python 3.8+
   - Node.js 18+
   - Docker Desktop (실행 상태)

### 🚀 자동 실행 (권장)

```bash
# 1. 최초 1회 설정
setup.bat

# 2. 앱 실행 (Docker Desktop이 실행된 상태에서)
start.bat

# 3. 앱 종료
stop.bat
```

### 📋 수동 실행

#### 1. 환경 설정

```bash
# backend/.env 파일 생성 (.env.example 참고)
cd backend
cp .env.example .env
```

다음 API 키들을 `.env` 파일에 설정하세요:
```
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

#### 2. Weaviate 벡터 스토어 실행

```bash
# ⚠️ Docker Desktop이 실행된 상태에서만 작동
docker-compose up -d
```

#### 3. 백엔드 실행 (FastAPI)

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

#### 4. 프론트엔드 실행 (Next.js)

```bash
cd frontend
npm install
npm run dev
```

## 📋 사용 방법

1. **문서 업로드**: PDF, DOCX, TXT 파일 업로드
2. **에세이 유형 선택**: 학술적/자유형/문학적 중 선택
3. **첨삭 요청**: AI가 장르별 특성에 맞게 첨삭 제공

## 🏗️ 아키텍처

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Next.js       │───▶│   FastAPI       │───▶│   Weaviate      │
│   Frontend      │    │   Backend       │    │   Vector Store  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  Claude/ChatGPT │
                       │     APIs        │
                       └─────────────────┘
```

## 🔧 개발 상태

- ✅ 프로젝트 구조 생성
- ✅ Weaviate 벡터 스토어 설정
- ✅ 문서 처리 (PDF/DOCX/TXT)
- ✅ LLM API 연동 (Claude + ChatGPT)
- 🚧 에세이 첨삭 로직
- 🚧 UI 컴포넌트

## 🧪 테스트

```bash
# 백엔드 API 테스트
curl http://localhost:8000/health

# Weaviate 연결 확인
curl http://localhost:8080/v1/meta
```