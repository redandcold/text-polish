from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.document_processor import document_processor
from services.weaviate_client import weaviate_client
from services.llm_service import llm_service

load_dotenv()

app = FastAPI(title="Essay Editor RAG API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class EssayRequest(BaseModel):
    content: str
    essay_type: str  # "academic", "free_form", "literary"
    model: Optional[str] = "claude"  # "claude" or "gpt"
    use_rag: Optional[bool] = True  # Enable/disable RAG
    
class EssayResponse(BaseModel):
    original_content: str
    edited_content: str
    suggestions: List[str]
    feedback: str

@app.get("/")
async def root():
    return {"message": "Essay Editor RAG API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

class UploadDocumentRequest(BaseModel):
    essay_type: str  # "academic", "free_form", "literary"
    title: str
    category: Optional[str] = None
    subject: Optional[str] = None
    style: Optional[str] = None
    tone: Optional[str] = None
    genre: Optional[str] = None
    technique: Optional[str] = None

@app.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    essay_type: str = "academic",
    title: str = "",
    category: str = "",
    subject: str = "",
    style: str = "",
    tone: str = "",
    genre: str = "",
    technique: str = ""
):
    try:
        file_content = await file.read()
        result = document_processor.process_file(file.filename, file_content)

        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])

        # Determine collection name
        class_name_map = {
            "academic": "AcademicEssay",
            "free_form": "FreeformWriting",
            "literary": "LiteraryWriting"
        }
        class_name = class_name_map.get(essay_type, "AcademicEssay")

        # Prepare metadata based on essay type
        metadata = {}
        if essay_type == "academic":
            metadata = {
                "category": category or "general",
                "subject": subject or "general"
            }
        elif essay_type == "free_form":
            metadata = {
                "style": style or "personal",
                "tone": tone or "casual"
            }
        elif essay_type == "literary":
            metadata = {
                "genre": genre or "prose",
                "technique": technique or "narrative"
            }

        # Prepare documents for vector store
        doc_title = title or file.filename
        documents = document_processor.prepare_for_vectorstore(
            result["text"],
            title=doc_title,
            metadata=metadata
        )

        # Add to vector store
        added_count = 0
        for doc in documents:
            if weaviate_client.add_document(class_name, doc):
                added_count += 1

        return {
            "filename": file.filename,
            "status": "processed and stored",
            "essay_type": essay_type,
            "collection": class_name,
            "text_length": len(result["text"]),
            "word_count": result.get("word_count", 0),
            "chunks_stored": added_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File processing failed: {str(e)}")

@app.post("/edit-essay", response_model=EssayResponse)
async def edit_essay(request: EssayRequest):
    try:
        # RAG 사용 여부에 따라 문서 검색
        context_docs = []
        if request.use_rag:
            class_name_map = {
                "academic": "AcademicEssay",
                "free_form": "FreeformWriting",
                "literary": "LiteraryWriting"
            }

            class_name = class_name_map.get(request.essay_type, "AcademicEssay")
            context_docs = weaviate_client.search_similar(class_name, request.content[:500])

        # LLM을 통한 에세이 첨삭
        use_claude = request.model == "claude"
        result = await llm_service.edit_essay(
            request.content,
            request.essay_type,
            context_docs,
            use_claude=use_claude
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        # 응답 파싱 (간단 구현)
        response_text = result["response"]
        
        # Prepare feedback message
        rag_status = f"with {result['context_used']} reference documents" if request.use_rag else "without RAG (LLM only)"
        feedback_msg = f"Processed using {result['llm_used']} {rag_status}"

        return EssayResponse(
            original_content=request.content,
            edited_content=response_text,
            suggestions=["AI-generated suggestions based on analysis"],
            feedback=feedback_msg
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Essay editing failed: {str(e)}")

@app.get("/essay-types")
async def get_essay_types():
    return {
        "types": [
            {"id": "academic", "name": "Academic Essay", "description": "Scholarly writing with citations and formal structure"},
            {"id": "free_form", "name": "Free-form Writing", "description": "Personal essays and creative non-fiction"},
            {"id": "literary", "name": "Literary Writing", "description": "Creative writing including poetry and prose"}
        ]
    }

@app.get("/available-models")
async def get_available_models():
    models = []

    if llm_service.openai_client:
        models.append({
            "id": "gpt",
            "name": "GPT (OpenAI)",
            "description": "ChatGPT model for essay editing",
            "available": True
        })

    if llm_service.anthropic_client:
        models.append({
            "id": "claude",
            "name": "Claude (Anthropic)",
            "description": "Claude model for essay editing",
            "available": True
        })

    return {"models": models}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)