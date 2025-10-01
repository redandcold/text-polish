import weaviate
import weaviate.classes as wvc
from weaviate.classes.config import Configure, Property, DataType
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
            client = weaviate.connect_to_custom(
                http_host="localhost",
                http_port=8080,
                http_secure=False,
                grpc_host="localhost",
                grpc_port=50051,
                grpc_secure=False,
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

        try:
            # Academic Essay Collection
            if not self.client.collections.exists("AcademicEssay"):
                self.client.collections.create(
                    name="AcademicEssay",
                    description="Academic essay examples and guidelines",
                    vectorizer_config=Configure.Vectorizer.none(),
                    properties=[
                        Property(name="title", data_type=DataType.TEXT),
                        Property(name="content", data_type=DataType.TEXT),
                        Property(name="category", data_type=DataType.TEXT),
                        Property(name="subject", data_type=DataType.TEXT),
                    ]
                )
                print("✅ Created collection: AcademicEssay")
            else:
                print("📋 Collection already exists: AcademicEssay")

            # Free-form Writing Collection
            if not self.client.collections.exists("FreeformWriting"):
                self.client.collections.create(
                    name="FreeformWriting",
                    description="Free-form writing examples and guidelines",
                    vectorizer_config=Configure.Vectorizer.none(),
                    properties=[
                        Property(name="title", data_type=DataType.TEXT),
                        Property(name="content", data_type=DataType.TEXT),
                        Property(name="style", data_type=DataType.TEXT),
                        Property(name="tone", data_type=DataType.TEXT),
                    ]
                )
                print("✅ Created collection: FreeformWriting")
            else:
                print("📋 Collection already exists: FreeformWriting")

            # Literary Writing Collection
            if not self.client.collections.exists("LiteraryWriting"):
                self.client.collections.create(
                    name="LiteraryWriting",
                    description="Literary writing examples and techniques",
                    vectorizer_config=Configure.Vectorizer.none(),
                    properties=[
                        Property(name="title", data_type=DataType.TEXT),
                        Property(name="content", data_type=DataType.TEXT),
                        Property(name="genre", data_type=DataType.TEXT),
                        Property(name="technique", data_type=DataType.TEXT),
                    ]
                )
                print("✅ Created collection: LiteraryWriting")
            else:
                print("📋 Collection already exists: LiteraryWriting")

        except Exception as e:
            print(f"❌ Failed to create collections: {e}")

    def add_document(self, class_name: str, document: Dict[str, Any]) -> bool:
        if not self.client:
            return False

        try:
            collection = self.client.collections.get(class_name)
            collection.data.insert(properties=document)
            return True
        except Exception as e:
            print(f"❌ Failed to add document to {class_name}: {e}")
            return False

    def search_similar(self, class_name: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        if not self.client:
            return []

        try:
            collection = self.client.collections.get(class_name)
            response = collection.query.near_text(
                query=query,
                limit=limit,
                return_properties=["title", "content", "category", "subject", "style", "tone", "genre", "technique"]
            )

            results = []
            for obj in response.objects:
                results.append(obj.properties)

            return results

        except Exception as e:
            print(f"❌ Search failed in {class_name}: {e}")
            return []

    def get_all_documents(self, class_name: str) -> List[Dict[str, Any]]:
        if not self.client:
            return []

        try:
            collection = self.client.collections.get(class_name)
            response = collection.query.fetch_objects(
                limit=100,
                return_properties=["title", "content", "category", "subject", "style", "tone", "genre", "technique"]
            )

            results = []
            for obj in response.objects:
                results.append(obj.properties)

            return results

        except Exception as e:
            print(f"❌ Failed to get documents from {class_name}: {e}")
            return []

    def __del__(self):
        """Cleanup: close connection when object is destroyed"""
        if self.client:
            try:
                self.client.close()
            except:
                pass

# Global instance
weaviate_client = WeaviateClient()
