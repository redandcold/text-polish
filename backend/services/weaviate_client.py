import weaviate
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

class WeaviateClient:
    def __init__(self):
        self.client = self._initialize_client()
        self._create_schemas()
    
    def _initialize_client(self):
        weaviate_url = os.getenv("WEAVIATE_URL", "http://localhost:8080")
        
        try:
            client = weaviate.Client(
                url=weaviate_url,
                timeout_config=(5, 15)
            )
            
            # Test connection
            if client.is_ready():
                print("✅ Weaviate client connected successfully")
                return client
            else:
                print("❌ Weaviate is not ready")
                return None
        except Exception as e:
            print(f"❌ Failed to connect to Weaviate: {e}")
            return None
    
    def _create_schemas(self):
        if not self.client:
            return
            
        # Academic Essay Schema
        academic_schema = {
            "class": "AcademicEssay",
            "description": "Academic essay examples and guidelines",
            "properties": [
                {
                    "name": "title",
                    "dataType": ["text"],
                    "description": "Title of the document"
                },
                {
                    "name": "content",
                    "dataType": ["text"],
                    "description": "Main content of the document"
                },
                {
                    "name": "category",
                    "dataType": ["text"],
                    "description": "Document category (guidelines, examples, structure)"
                },
                {
                    "name": "subject",
                    "dataType": ["text"],
                    "description": "Academic subject or field"
                }
            ],
            "vectorizer": "text2vec-transformers",
            "moduleConfig": {
                "text2vec-transformers": {
                    "poolingStrategy": "masked_mean",
                    "model": "sentence-transformers/all-MiniLM-L6-v2"
                }
            }
        }
        
        # Free-form Writing Schema
        freeform_schema = {
            "class": "FreeformWriting",
            "description": "Free-form writing examples and guidelines",
            "properties": [
                {
                    "name": "title",
                    "dataType": ["text"],
                    "description": "Title of the document"
                },
                {
                    "name": "content",
                    "dataType": ["text"],
                    "description": "Main content of the document"
                },
                {
                    "name": "style",
                    "dataType": ["text"],
                    "description": "Writing style (personal, blog, creative-nonfiction)"
                },
                {
                    "name": "tone",
                    "dataType": ["text"],
                    "description": "Tone of the writing"
                }
            ],
            "vectorizer": "text2vec-transformers",
            "moduleConfig": {
                "text2vec-transformers": {
                    "poolingStrategy": "masked_mean",
                    "model": "sentence-transformers/all-MiniLM-L6-v2"
                }
            }
        }
        
        # Literary Writing Schema
        literary_schema = {
            "class": "LiteraryWriting",
            "description": "Literary writing examples and techniques",
            "properties": [
                {
                    "name": "title",
                    "dataType": ["text"],
                    "description": "Title of the document"
                },
                {
                    "name": "content",
                    "dataType": ["text"],
                    "description": "Main content of the document"
                },
                {
                    "name": "genre",
                    "dataType": ["text"],
                    "description": "Literary genre (poetry, prose, drama)"
                },
                {
                    "name": "technique",
                    "dataType": ["text"],
                    "description": "Literary techniques used"
                }
            ],
            "vectorizer": "text2vec-transformers",
            "moduleConfig": {
                "text2vec-transformers": {
                    "poolingStrategy": "masked_mean",
                    "model": "sentence-transformers/all-MiniLM-L6-v2"
                }
            }
        }
        
        # Create schemas if they don't exist
        schemas = [academic_schema, freeform_schema, literary_schema]
        
        for schema in schemas:
            class_name = schema["class"]
            try:
                if not self.client.schema.exists(class_name):
                    self.client.schema.create_class(schema)
                    print(f"✅ Created schema: {class_name}")
                else:
                    print(f"📋 Schema already exists: {class_name}")
            except Exception as e:
                print(f"❌ Failed to create schema {class_name}: {e}")
    
    def add_document(self, class_name: str, document: Dict[str, Any]) -> bool:
        if not self.client:
            return False
            
        try:
            self.client.data_object.create(
                data_object=document,
                class_name=class_name
            )
            return True
        except Exception as e:
            print(f"❌ Failed to add document to {class_name}: {e}")
            return False
    
    def search_similar(self, class_name: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        if not self.client:
            return []
            
        try:
            result = (
                self.client.query
                .get(class_name, ["title", "content", "category", "subject", "style", "tone", "genre", "technique"])
                .with_near_text({"concepts": [query]})
                .with_limit(limit)
                .do()
            )
            
            if "data" in result and "Get" in result["data"] and class_name in result["data"]["Get"]:
                return result["data"]["Get"][class_name]
            return []
            
        except Exception as e:
            print(f"❌ Search failed in {class_name}: {e}")
            return []
    
    def get_all_documents(self, class_name: str) -> List[Dict[str, Any]]:
        if not self.client:
            return []
            
        try:
            result = (
                self.client.query
                .get(class_name, ["title", "content", "category", "subject", "style", "tone", "genre", "technique"])
                .do()
            )
            
            if "data" in result and "Get" in result["data"] and class_name in result["data"]["Get"]:
                return result["data"]["Get"][class_name]
            return []
            
        except Exception as e:
            print(f"❌ Failed to get documents from {class_name}: {e}")
            return []

# Global instance
weaviate_client = WeaviateClient()