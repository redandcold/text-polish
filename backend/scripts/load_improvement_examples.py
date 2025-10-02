"""
JSON 파일에서 Before/After 첨삭 예시를 자동으로 로딩하는 스크립트

사용법:
    python scripts/load_improvement_examples.py

이 스크립트는 data/improvements/ 폴더의 JSON 파일들을 읽어서
자동으로 Weaviate에 저장합니다.
"""

import os
import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.improved_rag_schema import ImprovedRAGClient


def load_json_improvements(json_file_path: str, collection_name: str, client: ImprovedRAGClient):
    """JSON 파일에서 개선 예시를 읽어서 Weaviate에 저장"""

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            examples = json.load(f)

        print(f"\n[FILE] Loading: {Path(json_file_path).name}")
        print(f"   Target collection: {collection_name}")
        print(f"   Number of examples: {len(examples)}")

        success_count = 0
        for example in examples:
            if client.add_improvement_example(collection_name, example):
                success_count += 1

        print(f"   [OK] Successfully added: {success_count}/{len(examples)}")
        return success_count

    except Exception as e:
        print(f"   [ERROR] Error loading {json_file_path}: {e}")
        return 0


def main():
    print("=" * 70)
    print("Before/After Improvement Examples Auto Loading")
    print("=" * 70)

    # Create client
    client = ImprovedRAGClient()

    if not client.client:
        print("\n[ERROR] Cannot connect to Weaviate")
        print("   Make sure Docker is running: docker-compose up -d")
        return

    # Define JSON files and their target collections
    improvements_dir = Path(__file__).parent.parent / "data" / "improvements"

    file_mappings = {
        "academic_improvements.json": "AcademicImprovement",
        "freeform_improvements.json": "FreeformImprovement",
        "literary_improvements.json": "LiteraryImprovement"
    }

    total_loaded = 0

    # Load each JSON file
    for filename, collection_name in file_mappings.items():
        json_path = improvements_dir / filename

        if json_path.exists():
            count = load_json_improvements(str(json_path), collection_name, client)
            total_loaded += count
        else:
            print(f"\n[WARNING] File not found: {json_path}")

    print("\n" + "=" * 70)
    print(f"[OK] Loading complete! Total {total_loaded} examples stored.")
    print("=" * 70)

    # Print statistics
    print("\n[STATS] Collection statistics:")
    for collection_name in file_mappings.values():
        # We can't easily count with current client, so just show collection names
        print(f"   - {collection_name}")

    print("\n[NEXT] Next steps:")
    print("   1. Start backend: cd backend && uvicorn app.main:app --reload")
    print("   2. Start frontend: cd frontend && npm run dev")
    print("   3. Test essay editing with RAG enabled")


if __name__ == "__main__":
    main()
