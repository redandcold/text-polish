# Document Data Folders

이 폴더들은 RAG 시스템에 자동으로 로딩할 참고 문서를 저장하는 곳입니다.

## 폴더 구조

```
data/
├── academic/      # 학술 에세이 참고 문서
├── free_form/     # 자유 글쓰기 참고 문서
└── literary/      # 문학 작품 참고 문서
```

## 지원 파일 형식

- PDF (.pdf)
- Word 문서 (.docx)
- 텍스트 파일 (.txt)

## 사용 방법

### 1. 문서 배치

해당하는 에세이 유형의 폴더에 파일을 복사합니다:

```bash
# 예: 학술 에세이 참고 문서
cp your_academic_essay.pdf data/academic/

# 예: 자유 글쓰기 샘플
cp your_creative_writing.txt data/free_form/

# 예: 문학 작품
cp literary_example.pdf data/literary/
```

### 2. 자동 로딩 실행

```bash
cd backend
python scripts/load_documents.py
```

### 3. 확인

스크립트가 실행되면:
- 각 파일을 읽고 텍스트를 추출합니다
- 적절한 크기의 청크로 분할합니다
- Weaviate 벡터 스토어에 저장합니다
- 각 컬렉션의 통계를 출력합니다

## 팁

- **파일명**: 의미 있는 이름을 사용하세요 (파일명이 문서 제목으로 사용됩니다)
- **문서 품질**: 고품질의 참고 문서를 추가할수록 첨삭 품질이 향상됩니다
- **다양성**: 다양한 스타일과 주제의 문서를 추가하세요
- **재실행**: 스크립트는 여러 번 실행해도 안전합니다 (중복 저장됨)

## 예시 문서 추천

### Academic (학술)
- 논문 샘플
- 학술 에세이 가이드
- 논증 구조 예시

### Free-form (자유)
- 개인 에세이
- 칼럼
- 블로그 글

### Literary (문학)
- 단편 소설
- 시
- 문학 비평
