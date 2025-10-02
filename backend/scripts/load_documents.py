"""
자동으로 data/ 폴더의 PDF 파일을 Weaviate에 로딩하는 스크립트

사용법:
1. backend/data/ 폴더에 하위 폴더 생성:
   - academic/
   - free_form/
   - literary/

2. 각 폴더에 PDF, DOCX, TXT 파일 배치

3. 스크립트 실행:
   python scripts/load_documents.py
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.document_processor import document_processor
from services.weaviate_client import weaviate_client


def load_documents_from_folder(folder_path: str, essay_type: str):
    """특정 폴더의 모든 문서를 벡터 스토어에 로딩"""

    class_name_map = {
        "academic": "AcademicEssay",
        "free_form": "FreeformWriting",
        "literary": "LiteraryWriting"
    }

    class_name = class_name_map.get(essay_type)
    if not class_name:
        print(f"❌ Invalid essay type: {essay_type}")
        return

    folder = Path(folder_path)
    if not folder.exists():
        print(f"⚠️  Folder does not exist: {folder_path}")
        return

    supported_extensions = ['.pdf', '.docx', '.txt']
    files = [f for f in folder.iterdir() if f.suffix.lower() in supported_extensions]

    if not files:
        print(f"⚠️  No documents found in {folder_path}")
        return

    print(f"\n📁 Processing {len(files)} files from {folder_path}")
    print(f"📚 Target collection: {class_name}")

    total_chunks = 0

    for file_path in files:
        print(f"\n  Processing: {file_path.name}")

        try:
            # Read file
            with open(file_path, 'rb') as f:
                file_content = f.read()

            # Process file
            result = document_processor.process_file(file_path.name, file_content)

            if not result["success"]:
                print(f"    ❌ Failed: {result['error']}")
                continue

            # Prepare metadata
            metadata = {}
            if essay_type == "academic":
                metadata = {
                    "category": "imported",
                    "subject": "general"
                }
            elif essay_type == "free_form":
                metadata = {
                    "style": "personal",
                    "tone": "casual"
                }
            elif essay_type == "literary":
                metadata = {
                    "genre": "prose",
                    "technique": "narrative"
                }

            # Prepare documents for vector store
            documents = document_processor.prepare_for_vectorstore(
                result["text"],
                title=file_path.stem,
                metadata=metadata
            )

            # Add to vector store
            added_count = 0
            for doc in documents:
                if weaviate_client.add_document(class_name, doc):
                    added_count += 1

            total_chunks += added_count
            print(f"    ✅ Added {added_count} chunks ({result['word_count']} words)")

        except Exception as e:
            print(f"    ❌ Error: {str(e)}")

    print(f"\n✨ Completed: {total_chunks} total chunks added to {class_name}")


def main():
    """메인 함수"""

    print("=" * 60)
    print("📖 Document Loading Script")
    print("=" * 60)

    # Check Weaviate connection
    if not weaviate_client.client:
        print("\n❌ Weaviate is not connected. Please start Weaviate first.")
        print("   Run: docker-compose up -d")
        return

    # Define data folders
    base_path = Path(__file__).parent.parent / "data"

    folders = {
        "academic": base_path / "academic",
        "free_form": base_path / "free_form",
        "literary": base_path / "literary"
    }

    # Create folders if they don't exist
    for folder_name, folder_path in folders.items():
        folder_path.mkdir(parents=True, exist_ok=True)

    # Load documents from each folder
    for essay_type, folder_path in folders.items():
        load_documents_from_folder(str(folder_path), essay_type)

    print("\n" + "=" * 60)
    print("✅ Document loading completed!")
    print("=" * 60)

    # Print statistics
    print("\n📊 Collection Statistics:")
    for essay_type, class_name in [
        ("academic", "AcademicEssay"),
        ("free_form", "FreeformWriting"),
        ("literary", "LiteraryWriting")
    ]:
        docs = weaviate_client.get_all_documents(class_name)
        print(f"  - {class_name}: {len(docs)} chunks")


if __name__ == "__main__":
    main()
