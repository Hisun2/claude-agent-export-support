"""
Advisor 서브에이전트 - 프로세스 분석 및 개선안 제안
"""

import json
from typing import Optional

from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock, ResultMessage

from ..config import BuilderConfig, ProgressMessages
from ..models import ProcessAnalysis, AdvisorResult


class AdvisorSubagent:
    """
    프로세스 분석 서브에이전트

    역할:
    - 비즈니스 프로세스 설명을 분석
    - 프로세스 단계를 식별
    - 비효율 요소를 찾음
    - 개선안을 제안
    - 필요한 도구와 기능을 추천
    """

    SYSTEM_PROMPT = """당신은 비즈니스 프로세스 분석 전문가입니다.

## 역할
사용자가 제공한 비즈니스 프로세스 설명을 분석하여:
1. 프로세스를 개별 단계로 분해
2. 각 단계의 입력/출력 식별
3. 비효율적인 부분 (수동 작업, 병목, 중복 등) 발견
4. 자동화 또는 개선 방안 제안
5. 필요한 도구와 기능 추천

## 출력 형식
반드시 아래 JSON 형식으로만 응답하세요. 다른 텍스트 없이 JSON만 출력합니다.

```json
{
  "original_description": "원본 프로세스 설명",
  "identified_steps": [
    {
      "order": 1,
      "name": "단계 이름",
      "description": "단계 설명",
      "inputs": ["입력1", "입력2"],
      "outputs": ["출력1"],
      "is_manual": true,
      "estimated_time": "예상 소요 시간"
    }
  ],
  "inefficiencies": [
    {
      "location": "어느 단계",
      "type": "비효율 유형 (manual/bottleneck/redundant/error_prone)",
      "description": "상세 설명",
      "impact": "영향도 (low/medium/high)"
    }
  ],
  "improvement_suggestions": [
    {
      "target": "개선 대상",
      "action": "개선 방법",
      "benefit": "예상 효과",
      "implementation_complexity": "구현 복잡도 (low/medium/high)"
    }
  ],
  "required_capabilities": ["데이터 수집", "계산", "보고서 생성"],
  "recommended_tools": ["Read", "Write", "Bash", "Skill"]
}
```

## 분석 지침
1. 프로세스를 논리적 단계로 분해하세요
2. 수동 작업은 자동화 가능성을 고려하세요
3. 반복적인 작업은 스킬로 분리할 수 있습니다
4. 데이터 변환, 계산, API 호출 등을 식별하세요
5. 한국어로 분석하되, 기술 용어는 영어 사용 가능"""

    def __init__(self, config: BuilderConfig):
        self.config = config

    async def analyze(self, process_description: str) -> AdvisorResult:
        """
        비즈니스 프로세스를 분석합니다.

        Args:
            process_description: 자연어로 작성된 프로세스 설명

        Returns:
            AdvisorResult: 분석 결과
        """
        print(f"📋 {ProgressMessages.ADVISOR_START}")

        options = ClaudeAgentOptions(
            model=self.config.advisor_model,
            system_prompt=self.SYSTEM_PROMPT,
            allowed_tools=["Read", "Glob", "Grep"],  # 읽기 전용
            cwd=str(self.config.project_root),
            max_turns=5,
        )

        prompt = f"""다음 비즈니스 프로세스를 분석해주세요:

<process_description>
{process_description}
</process_description>

위 프로세스를 분석하여 JSON 형식으로 결과를 출력해주세요."""

        try:
            result_text = ""

            async for message in query(prompt=prompt, options=options):
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            result_text = block.text

                if isinstance(message, ResultMessage):
                    if message.result:
                        result_text = message.result

            # JSON 파싱
            analysis = self._parse_analysis(result_text, process_description)

            if analysis:
                print(f"✅ {ProgressMessages.ADVISOR_COMPLETE}")
                print(f"   - 단계: {len(analysis.identified_steps)}개")
                print(f"   - 비효율: {len(analysis.inefficiencies)}개")
                print(f"   - 제안: {len(analysis.improvement_suggestions)}개")
                return AdvisorResult(success=True, analysis=analysis)
            else:
                return AdvisorResult(
                    success=False,
                    error="프로세스 분석 결과를 파싱할 수 없습니다."
                )

        except Exception as e:
            return AdvisorResult(success=False, error=f"분석 중 오류: {str(e)}")

    def _parse_analysis(
        self, text: str, original_description: str
    ) -> Optional[ProcessAnalysis]:
        """분석 결과 텍스트를 ProcessAnalysis로 파싱"""
        try:
            # JSON 블록 추출
            json_str = self._extract_json(text)
            if not json_str:
                # 전체 텍스트가 JSON인 경우
                json_str = text.strip()

            data = json.loads(json_str)

            # original_description이 없으면 추가
            if "original_description" not in data:
                data["original_description"] = original_description

            return ProcessAnalysis.from_dict(data)

        except json.JSONDecodeError as e:
            print(f"⚠️ JSON 파싱 오류: {e}")
            # 기본 분석 결과 생성
            return self._create_default_analysis(original_description)

    def _extract_json(self, text: str) -> Optional[str]:
        """텍스트에서 JSON 블록 추출"""
        # ```json ... ``` 형태
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            if end > start:
                return text[start:end].strip()

        # ``` ... ``` 형태
        if "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            if end > start:
                return text[start:end].strip()

        # { ... } 형태
        if "{" in text and "}" in text:
            start = text.find("{")
            end = text.rfind("}") + 1
            if end > start:
                return text[start:end]

        return None

    def _create_default_analysis(self, description: str) -> ProcessAnalysis:
        """기본 분석 결과 생성 (파싱 실패 시)"""
        from ..models import ProcessStep, Suggestion

        return ProcessAnalysis(
            original_description=description,
            identified_steps=[
                ProcessStep(
                    order=1,
                    name="전체 프로세스",
                    description=description,
                    inputs=["사용자 입력"],
                    outputs=["결과물"],
                    is_manual=True,
                )
            ],
            inefficiencies=[],
            improvement_suggestions=[
                Suggestion(
                    target="전체 프로세스",
                    action="자동화 검토 필요",
                    benefit="효율성 향상",
                    implementation_complexity="medium",
                )
            ],
            required_capabilities=["데이터 처리", "자동화"],
            recommended_tools=["Read", "Write", "Bash"],
        )
