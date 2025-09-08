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

@app.post("/upload-document")
async def upload_document(file: UploadFile = File(...)):
    try:
        file_content = await file.read()
        result = document_processor.process_file(file.filename, file_content)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {
            "filename": file.filename,
            "status": "processed",
            "text_length": len(result["text"]),
            "word_count": result.get("word_count", 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File processing failed: {str(e)}")

@app.post("/edit-essay", response_model=EssayResponse)
async def edit_essay(request: EssayRequest):
    try:
        # 장르별 벡터 스토어에서 관련 문서 검색
        class_name_map = {
            "academic": "AcademicEssay",
            "free_form": "FreeformWriting", 
            "literary": "LiteraryWriting"
        }
        
        class_name = class_name_map.get(request.essay_type, "AcademicEssay")
        context_docs = weaviate_client.search_similar(class_name, request.content[:500])
        
        # LLM을 통한 에세이 첨삭
        result = await llm_service.edit_essay(
            request.content, 
            request.essay_type, 
            context_docs
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        # 응답 파싱 (간단 구현)
        response_text = result["response"]
        
        return EssayResponse(
            original_content=request.content,
            edited_content=response_text,
            suggestions=["AI-generated suggestions based on analysis"],
            feedback=f"Processed using {result['llm_used']} with {result['context_used']} reference documents"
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)