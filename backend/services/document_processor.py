import PyPDF2
import docx
from typing import List, Dict, Any
import io
import os
from pathlib import Path

class DocumentProcessor:
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt']
    
    def extract_text_from_pdf(self, file_content: bytes) -> str:
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text.strip()
        except Exception as e:
            print(f"❌ Error extracting PDF: {e}")
            return ""
    
    def extract_text_from_docx(self, file_content: bytes) -> str:
        try:
            doc_file = io.BytesIO(file_content)
            doc = docx.Document(doc_file)
            
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return text.strip()
        except Exception as e:
            print(f"❌ Error extracting DOCX: {e}")
            return ""
    
    def extract_text_from_txt(self, file_content: bytes) -> str:
        try:
            return file_content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                return file_content.decode('cp949')  # Korean encoding
            except:
                return file_content.decode('latin1')  # Fallback
    
    def process_file(self, filename: str, file_content: bytes) -> Dict[str, Any]:
        file_ext = Path(filename).suffix.lower()
        
        if file_ext not in self.supported_formats:
            return {
                "success": False,
                "error": f"Unsupported file format: {file_ext}",
                "text": ""
            }
        
        try:
            if file_ext == '.pdf':
                text = self.extract_text_from_pdf(file_content)
            elif file_ext == '.docx':
                text = self.extract_text_from_docx(file_content)
            elif file_ext == '.txt':
                text = self.extract_text_from_txt(file_content)
            else:
                return {
                    "success": False,
                    "error": f"Handler not implemented for {file_ext}",
                    "text": ""
                }
            
            if not text.strip():
                return {
                    "success": False,
                    "error": "No text could be extracted from the file",
                    "text": ""
                }
            
            return {
                "success": True,
                "text": text,
                "filename": filename,
                "file_type": file_ext,
                "word_count": len(text.split()),
                "char_count": len(text)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error processing file: {str(e)}",
                "text": ""
            }
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        텍스트를 청크로 나누어 벡터 스토어에 저장하기 적합하게 만듭니다.
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # 문장 경계에서 자르려고 시도
            if end < len(text):
                # 마지막 문장 부호나 개행을 찾아서 자르기
                for delimiter in ['. ', '! ', '? ', '\n\n', '\n']:
                    last_delimiter = text.rfind(delimiter, start, end)
                    if last_delimiter != -1:
                        end = last_delimiter + len(delimiter)
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # 오버랩을 고려하여 다음 시작점 설정
            start = max(start + 1, end - overlap)
        
        return chunks
    
    def prepare_for_vectorstore(self, text: str, title: str = "", metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        텍스트를 벡터 스토어에 저장할 수 있는 형태로 준비합니다.
        """
        if metadata is None:
            metadata = {}
        
        chunks = self.chunk_text(text)
        documents = []
        
        for i, chunk in enumerate(chunks):
            doc = {
                "title": title or f"Document chunk {i+1}",
                "content": chunk,
                **metadata
            }
            documents.append(doc)
        
        return documents

# Global instance
document_processor = DocumentProcessor()