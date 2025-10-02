"""
개선된 RAG 스키마: Before/After 첨삭 예시 저장

이 스키마는 단순히 "좋은 글"을 저장하는 대신,
구체적인 "수정 전 → 수정 후" 쌍과 설명을 저장합니다.
"""

import weaviate
from weaviate.classes.config import Configure, Property, DataType
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()


class ImprovedRAGClient:
    """Before/After 첨삭 예시를 저장하는 개선된 RAG 클라이언트"""

    def __init__(self):
        self.client = self._initialize_client()
        self._create_improved_schemas()

    def _initialize_client(self):
        try:
            client = weaviate.connect_to_custom(
                http_host="localhost",
                http_port=8080,
                http_secure=False,
                grpc_host="localhost",
                grpc_port=50051,
                grpc_secure=False,
            )

            if client.is_ready():
                print("[OK] Improved RAG client connected successfully")
                return client
            else:
                print("[ERROR] Weaviate is not ready")
                return None
        except Exception as e:
            print(f"[ERROR] Failed to connect to Weaviate: {e}")
            return None

    def _create_improved_schemas(self):
        """Before/After 구조의 컬렉션 생성"""
        if not self.client:
            return

        try:
            # Academic Writing Improvements
            if not self.client.collections.exists("AcademicImprovement"):
                self.client.collections.create(
                    name="AcademicImprovement",
                    description="Academic writing improvement examples (before/after pairs)",
                    vectorizer_config=Configure.Vectorizer.none(),
                    properties=[
                        Property(name="title", data_type=DataType.TEXT),
                        Property(name="original_text", data_type=DataType.TEXT),
                        Property(name="improved_text", data_type=DataType.TEXT),
                        Property(name="explanation", data_type=DataType.TEXT),
                        Property(name="issue_type", data_type=DataType.TEXT),  # 문법, 논리, 표현, 구조
                        Property(name="category", data_type=DataType.TEXT),
                        Property(name="subject", data_type=DataType.TEXT),
                    ]
                )
                print("[OK] Created collection: AcademicImprovement")
            else:
                print("[INFO] Collection already exists: AcademicImprovement")

            # Free-form Writing Improvements
            if not self.client.collections.exists("FreeformImprovement"):
                self.client.collections.create(
                    name="FreeformImprovement",
                    description="Free-form writing improvement examples (before/after pairs)",
                    vectorizer_config=Configure.Vectorizer.none(),
                    properties=[
                        Property(name="title", data_type=DataType.TEXT),
                        Property(name="original_text", data_type=DataType.TEXT),
                        Property(name="improved_text", data_type=DataType.TEXT),
                        Property(name="explanation", data_type=DataType.TEXT),
                        Property(name="issue_type", data_type=DataType.TEXT),
                        Property(name="style", data_type=DataType.TEXT),
                        Property(name="tone", data_type=DataType.TEXT),
                    ]
                )
                print("[OK] Created collection: FreeformImprovement")
            else:
                print("[INFO] Collection already exists: FreeformImprovement")

            # Literary Writing Improvements
            if not self.client.collections.exists("LiteraryImprovement"):
                self.client.collections.create(
                    name="LiteraryImprovement",
                    description="Literary writing improvement examples (before/after pairs)",
                    vectorizer_config=Configure.Vectorizer.none(),
                    properties=[
                        Property(name="title", data_type=DataType.TEXT),
                        Property(name="original_text", data_type=DataType.TEXT),
                        Property(name="improved_text", data_type=DataType.TEXT),
                        Property(name="explanation", data_type=DataType.TEXT),
                        Property(name="issue_type", data_type=DataType.TEXT),
                        Property(name="genre", data_type=DataType.TEXT),
                        Property(name="technique", data_type=DataType.TEXT),
                    ]
                )
                print("[OK] Created collection: LiteraryImprovement")
            else:
                print("[INFO] Collection already exists: LiteraryImprovement")

        except Exception as e:
            print(f"[ERROR] Failed to create improved collections: {e}")

    def add_improvement_example(self, class_name: str, example: Dict[str, Any]) -> bool:
        """개선 예시 추가"""
        if not self.client:
            return False

        try:
            collection = self.client.collections.get(class_name)
            collection.data.insert(properties=example)
            print(f"[OK] Added improvement example: {example.get('title')}")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to add example to {class_name}: {e}")
            return False

    def search_similar_improvements(self, class_name: str, query: str, issue_type: str = None, limit: int = 3) -> List[Dict[str, Any]]:
        """유사한 개선 예시 검색"""
        if not self.client:
            return []

        try:
            collection = self.client.collections.get(class_name)

            # Build filter if issue_type is provided
            where_filter = None
            if issue_type:
                where_filter = {
                    "path": ["issue_type"],
                    "operator": "Equal",
                    "valueText": issue_type
                }

            response = collection.query.near_text(
                query=query,
                limit=limit,
                return_properties=["title", "original_text", "improved_text", "explanation", "issue_type"]
            )

            results = []
            for obj in response.objects:
                results.append(obj.properties)

            return results

        except Exception as e:
            print(f"[ERROR] Search failed in {class_name}: {e}")
            return []

    def add_sample_data(self):
        """샘플 데이터 추가 (예시)"""

        # Academic examples
        academic_examples = [
            {
                "title": "수동태 → 능동태",
                "original_text": "이 연구는 학자들에 의해 수행되었다.",
                "improved_text": "학자들이 이 연구를 수행했다.",
                "explanation": "능동태를 사용하면 문장이 더 명확하고 직접적이 됩니다.",
                "issue_type": "문체",
                "category": "학술 글쓰기",
                "subject": "문장 구조"
            },
            {
                "title": "논증 강화",
                "original_text": "기후 변화는 심각하다. 따라서 우리는 행동해야 한다.",
                "improved_text": "기후 변화는 심각하다. IPCC 보고서에 따르면 2030년까지 1.5도 상승이 예상되므로, 즉각적인 대응이 필요하다.",
                "explanation": "근거와 데이터를 추가하여 논증을 강화합니다.",
                "issue_type": "논리",
                "category": "학술 글쓰기",
                "subject": "논증"
            },
            {
                "title": "모호한 표현 구체화",
                "original_text": "많은 연구자들이 이 방법을 사용한다.",
                "improved_text": "Smith et al. (2020)과 Jones (2021) 등 10편 이상의 최근 연구에서 이 방법을 채택했다.",
                "explanation": "구체적인 수치와 인용을 통해 신뢰성을 높입니다.",
                "issue_type": "표현",
                "category": "학술 글쓰기",
                "subject": "정확성"
            }
        ]

        # Free-form examples
        freeform_examples = [
            {
                "title": "감정 표현 강화",
                "original_text": "나는 슬펐다.",
                "improved_text": "가슴속 어딘가가 텅 비어버린 것 같았다. 마치 차가운 겨울바람이 내 안을 관통하는 듯했다.",
                "explanation": "구체적인 감각과 비유를 통해 감정을 생동감 있게 전달합니다.",
                "issue_type": "표현",
                "style": "서사적",
                "tone": "감성적"
            },
            {
                "title": "대화 자연스럽게",
                "original_text": "\"너는 그것을 하였느냐?\" 그가 물었다.",
                "improved_text": "\"했어?\" 그가 물었다.",
                "explanation": "실제 대화체처럼 자연스럽게 표현합니다.",
                "issue_type": "문체",
                "style": "대화체",
                "tone": "일상적"
            }
        ]

        # Literary examples
        literary_examples = [
            {
                "title": "은유 활용",
                "original_text": "시간이 빠르게 지나갔다.",
                "improved_text": "시간은 화살처럼 날아가 버렸다.",
                "explanation": "은유를 통해 시간의 빠름을 시각적으로 표현합니다.",
                "issue_type": "표현",
                "genre": "시",
                "technique": "은유"
            },
            {
                "title": "리듬 개선",
                "original_text": "바람이 불고, 나무가 흔들리고, 새가 날아갔다.",
                "improved_text": "바람 불고, 나무 흔들리고, 새 날아간다.",
                "explanation": "불필요한 조사를 생략하여 리듬감을 살립니다.",
                "issue_type": "문체",
                "genre": "시",
                "technique": "리듬"
            }
        ]

        # Add examples to vector store
        for ex in academic_examples:
            self.add_improvement_example("AcademicImprovement", ex)

        for ex in freeform_examples:
            self.add_improvement_example("FreeformImprovement", ex)

        for ex in literary_examples:
            self.add_improvement_example("LiteraryImprovement", ex)

        print("\n[OK] Sample data added successfully!")

    def __del__(self):
        """Cleanup: close connection when object is destroyed"""
        if hasattr(self, 'client') and self.client:
            try:
                self.client.close()
            except:
                pass


# Global instance
improved_rag_client = ImprovedRAGClient()


if __name__ == "__main__":
    print("=" * 60)
    print("Creating Improved RAG Schema")
    print("=" * 60)

    client = ImprovedRAGClient()

    # Add sample data
    print("\nAdding sample improvement examples...")
    client.add_sample_data()

    print("\n" + "=" * 60)
    print("✅ Schema creation and sample data loading completed!")
    print("=" * 60)
