"""
개선된 RAG 스키마 설정 및 샘플 데이터 로딩

사용법:
    python scripts/setup_improved_rag.py

이 스크립트는:
1. Before/After 구조의 새로운 컬렉션 생성
2. 샘플 첨삭 예시 데이터 추가
"""

import os
import sys

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.improved_rag_schema import ImprovedRAGClient


def main():
    print("=" * 70)
    print("개선된 RAG 시스템 설정")
    print("=" * 70)

    # Create client and schemas
    client = ImprovedRAGClient()

    if not client.client:
        print("\n❌ Weaviate에 연결할 수 없습니다. Docker를 실행했는지 확인하세요.")
        print("   실행 방법: docker-compose up -d")
        return

    # Add sample data
    print("\n샘플 첨삭 예시 데이터를 추가합니다...")
    client.add_sample_data()

    print("\n" + "=" * 70)
    print("✅ 설정 완료!")
    print("=" * 70)

    print("\n📊 생성된 컬렉션:")
    print("  - AcademicImprovement: 학술 글쓰기 첨삭 예시")
    print("  - FreeformImprovement: 자유 글쓰기 첨삭 예시")
    print("  - LiteraryImprovement: 문학 작품 첨삭 예시")

    print("\n💡 데이터 구조:")
    print("  - title: 개선 예시 제목")
    print("  - original_text: 수정 전 텍스트")
    print("  - improved_text: 수정 후 텍스트")
    print("  - explanation: 개선 이유 설명")
    print("  - issue_type: 문제 유형 (문법, 논리, 표현, 구조)")

    print("\n📝 다음 단계:")
    print("  1. backend/data/improvements/ 폴더에 더 많은 예시 추가")
    print("  2. JSON 형식으로 Before/After 쌍 저장")
    print("  3. 애플리케이션에서 개선된 RAG 사용")


if __name__ == "__main__":
    main()
