import openai
import anthropic
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import httpx
import asyncio

load_dotenv()

class LLMService:
    def __init__(self):
        self.openai_client = self._init_openai()
        self.anthropic_client = self._init_anthropic()
        
    def _init_openai(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            return openai.OpenAI(api_key=api_key)
        return None
    
    def _init_anthropic(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            return anthropic.Anthropic(api_key=api_key)
        return None
    
    async def generate_with_openai(self, 
                                 messages: List[Dict[str, str]], 
                                 model: str = "gpt-3.5-turbo",
                                 temperature: float = 0.7) -> Optional[str]:
        if not self.openai_client:
            return None
            
        try:
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ OpenAI API error: {e}")
            return None
    
    async def generate_with_claude(self, 
                                 messages: List[Dict[str, str]], 
                                 model: str = "claude-3-sonnet-20240229",
                                 temperature: float = 0.7) -> Optional[str]:
        if not self.anthropic_client:
            return None
            
        try:
            # Claude API expects a different format
            system_message = ""
            user_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    user_messages.append(msg)
            
            response = self.anthropic_client.messages.create(
                model=model,
                max_tokens=2000,
                temperature=temperature,
                system=system_message,
                messages=user_messages
            )
            return response.content[0].text
        except Exception as e:
            print(f"❌ Claude API error: {e}")
            return None
    
    def create_essay_editing_prompt(self, 
                                  essay_content: str, 
                                  essay_type: str, 
                                  context_documents: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        
        # 장르별 프롬프트 구성
        if essay_type == "academic":
            system_prompt = """당신은 학술적 글쓰기 전문가입니다. 주어진 에세이를 다음 기준으로 첨삭해주세요:
1. 논리적 구조와 일관성
2. 학술적 어조와 객관성
3. 인용 형식과 참고문헌
4. 논증의 명확성과 근거
5. 문법과 문체의 정확성

제공된 참고 자료를 바탕으로 구체적인 개선 방안을 제시하세요."""
            
        elif essay_type == "free_form":
            system_prompt = """당신은 자유로운 글쓰기 코치입니다. 주어진 글을 다음 관점에서 첨삭해주세요:
1. 개성과 창의성
2. 감정적 몰입도
3. 독자와의 소통
4. 스토리텔링과 흐름
5. 표현의 다양성

개인적 목소리를 살리면서도 독자에게 전달력을 높이는 방향으로 조언하세요."""
            
        elif essay_type == "literary":
            system_prompt = """당신은 문학 창작 지도자입니다. 주어진 작품을 다음 기준으로 첨삭해주세요:
1. 문학적 기법과 표현
2. 상징과 은유의 효과
3. 리듬과 운율
4. 감정적 깊이
5. 독창성과 예술성

문학적 가치를 높이는 구체적인 개선 방향을 제시하세요."""
        
        else:
            system_prompt = """당신은 전문적인 글쓰기 컨설턴트입니다. 주어진 글을 종합적으로 분석하고 개선점을 제시하세요."""
        
        # 컨텍스트 문서 정리
        context_text = ""
        if context_documents:
            context_text = "\n\n참고 자료:\n"
            for i, doc in enumerate(context_documents[:3]):  # 상위 3개만 사용
                context_text += f"\n{i+1}. {doc.get('title', 'Untitled')}\n"
                content = doc.get('content', '')[:500]  # 길이 제한
                context_text += f"{content}...\n"
        
        user_prompt = f"""다음 에세이를 첨삭해주세요:

{essay_content}

{context_text}

다음 형식으로 답변해주세요:

## 1. 전체적 평가
글의 강점과 약점을 간단히 요약하세요.

## 2. 구체적 개선점
문단별로 어떤 부분을 어떻게 개선해야 하는지 구체적으로 설명하세요.

## 3. 첨삭된 전체 글
원본 에세이를 완전히 다듬은 버전을 작성하세요. 모든 문장을 검토하고 필요한 부분을 개선하세요.

## 4. 주요 개선 사항
- 개선 사항 1
- 개선 사항 2
- 개선 사항 3

## 5. 추가 조언
향후 글쓰기에 도움이 될 팁을 제공하세요."""
        
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    
    async def edit_essay(self, 
                        essay_content: str, 
                        essay_type: str, 
                        context_documents: List[Dict[str, Any]] = None,
                        use_claude: bool = True) -> Dict[str, Any]:
        
        if context_documents is None:
            context_documents = []
        
        messages = self.create_essay_editing_prompt(essay_content, essay_type, context_documents)
        
        # LLM 선택 및 호출
        if use_claude and self.anthropic_client:
            response = await self.generate_with_claude(messages)
            llm_used = "Claude"
        elif self.openai_client:
            response = await self.generate_with_openai(messages)
            llm_used = "ChatGPT"
        else:
            return {
                "success": False,
                "error": "No LLM API available",
                "response": ""
            }
        
        if response:
            return {
                "success": True,
                "response": response,
                "llm_used": llm_used,
                "essay_type": essay_type,
                "context_used": len(context_documents)
            }
        else:
            return {
                "success": False,
                "error": f"Failed to get response from {llm_used}",
                "response": ""
            }

# Global instance
llm_service = LLMService()