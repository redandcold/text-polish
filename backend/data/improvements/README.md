# 개선된 RAG 데이터 구조

## Before/After 첨삭 예시 데이터

이 폴더는 "수정 전 → 수정 후" 쌍으로 구성된 첨삭 예시를 저장합니다.

## 데이터 구조

### 현재 기본 구조 (비효율적)
```json
{
  "title": "좋은 에세이 예시",
  "content": "전체 에세이 내용..."
}
```
❌ 문제: 단순히 좋은 글을 보여주는 것으로는 구체적인 개선 방법을 알기 어렵습니다.

### 개선된 구조 (효과적)
```json
{
  "title": "수동태 → 능동태 개선",
  "original_text": "이 연구는 학자들에 의해 수행되었다.",
  "improved_text": "학자들이 이 연구를 수행했다.",
  "explanation": "능동태를 사용하면 문장이 더 명확하고 직접적입니다.",
  "issue_type": "문체",
  "category": "academic"
}
```
✅ 장점: 구체적인 수정 전/후를 보여주고, 왜 개선되었는지 설명합니다.

## 데이터 예시 파일

### academic_improvements.json
```json
[
  {
    "title": "논리적 연결어 추가",
    "original_text": "기후 변화는 심각하다. 우리는 행동해야 한다.",
    "improved_text": "기후 변화는 심각하다. 따라서 우리는 즉각적으로 행동해야 한다.",
    "explanation": "논리적 연결어를 추가하여 문장 간 관계를 명확히 합니다.",
    "issue_type": "논리",
    "category": "academic",
    "subject": "논증"
  },
  {
    "title": "인용 추가로 근거 강화",
    "original_text": "많은 연구에서 이 방법이 효과적이라고 한다.",
    "improved_text": "Smith et al. (2020)의 연구에서 이 방법의 효과성이 입증되었다.",
    "explanation": "구체적인 인용을 통해 주장의 신뢰성을 높입니다.",
    "issue_type": "표현",
    "category": "academic",
    "subject": "근거"
  },
  {
    "title": "추상적 표현 구체화",
    "original_text": "상당히 많은 데이터를 수집했다.",
    "improved_text": "500개의 설문 응답을 수집했다.",
    "explanation": "정확한 수치를 제시하여 명확성을 높입니다.",
    "issue_type": "표현",
    "category": "academic",
    "subject": "정확성"
  }
]
```

### freeform_improvements.json
```json
[
  {
    "title": "평범한 표현 → 생동감 있는 묘사",
    "original_text": "아침 햇살이 밝았다.",
    "improved_text": "창문을 타고 흘러들어온 아침 햇살이 방 안을 황금빛으로 물들였다.",
    "explanation": "구체적인 감각 묘사로 장면을 생생하게 전달합니다.",
    "issue_type": "표현",
    "style": "서사적",
    "tone": "감성적"
  },
  {
    "title": "단조로운 문장 → 리듬감 부여",
    "original_text": "나는 걸었다. 그리고 생각했다. 그리고 멈췄다.",
    "improved_text": "걷고, 생각하고, 멈췄다.",
    "explanation": "문장 구조를 통일하여 리듬감을 만듭니다.",
    "issue_type": "문체",
    "style": "간결",
    "tone": "사색적"
  }
]
```

### literary_improvements.json
```json
[
  {
    "title": "직접적 표현 → 은유 사용",
    "original_text": "그는 매우 슬펐다.",
    "improved_text": "그의 마음은 잿빛 겨울 하늘처럼 무겁게 가라앉았다.",
    "explanation": "은유를 통해 감정을 시각적으로 표현합니다.",
    "issue_type": "표현",
    "genre": "시",
    "technique": "은유"
  },
  {
    "title": "설명적 문장 → 이미지 창조",
    "original_text": "바람이 세게 불었다.",
    "improved_text": "바람이 나무를 흔들고, 낙엽을 몰아쳤다.",
    "explanation": "행위의 결과를 보여주어 바람의 세기를 간접적으로 전달합니다.",
    "issue_type": "표현",
    "genre": "산문",
    "technique": "show, don't tell"
  }
]
```

## 효과적인 RAG 데이터 작성 원칙

1. **구체성**: 추상적인 조언보다 구체적인 예시
2. **쌍으로 제시**: Before/After를 함께 보여주기
3. **설명 포함**: 왜 개선되었는지 이유 설명
4. **분류 태깅**: issue_type으로 검색 가능하게
5. **다양성**: 여러 유형의 문제와 해결책 포함

## 데이터 추가 방법

### 방법 1: JSON 파일로 일괄 추가 (권장)
```python
import json
from services.improved_rag_schema import improved_rag_client

with open('data/improvements/academic_improvements.json', 'r', encoding='utf-8') as f:
    examples = json.load(f)

for example in examples:
    improved_rag_client.add_improvement_example("AcademicImprovement", example)
```

### 방법 2: 프론트엔드 UI로 추가
- 관리자 페이지를 통해 수동으로 예시 추가

### 방법 3: 스크립트로 자동 생성
- LLM을 활용하여 자동으로 Before/After 쌍 생성

## 권장 데이터량

- 각 카테고리별 최소 50개 이상의 예시
- 다양한 issue_type 커버 (문법 20%, 논리 30%, 표현 30%, 구조 20%)
- 실제 첨삭 사례를 바탕으로 작성
