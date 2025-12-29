"""
Planner 서브에이전트 - Worker 에이전트 구조 설계
"""

import json
from pathlib import Path
from typing import Optional, List

from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock, ResultMessage

from ..config import BuilderConfig, ProgressMessages
from ..models import ProcessAnalysis, WorkerPlan, PlannerResult, SkillDefinition


class PlannerSubagent:
    """
    에이전트 기획 서브에이전트

    역할:
    - Advisor의 분석 결과를 바탕으로 Worker 에이전트 구조 설계
    - Phase 기반 워크플로우 정의
    - 필요한 Skills 식별 (기존 스킬 재사용 vs 새로 생성)
    - 도구 요구사항 정의
    - 모델 추천 (sonnet, opus, haiku)
    """

    SYSTEM_PROMPT = """당신은 Claude Agent SDK 전문 설계자입니다.

## 역할
프로세스 분석 결과를 바탕으로 Worker 에이전트를 설계합니다:
1. Worker 에이전트 이름과 설명 정의
2. Phase 기반 워크플로우 구조 설계
3. 필요한 Skills 식별 (재사용 가능한 기존 스킬 vs 새로 생성할 스킬)
4. 도구 요구사항 정의
5. 적절한 모델 추천

## 설계 원칙
- Worker는 .claude/agents/ 에 Markdown 파일로 저장됩니다
- Skills는 .claude/skills/ 에 저장됩니다
- 재사용 가능한 작업은 Skill로 분리합니다
- Phase는 논리적 작업 단위로 구성합니다

## Worker 이름 규칙
- kebab-case 사용 (예: data-collector, report-generator)
- 역할을 명확히 나타내는 이름

## 출력 형식
반드시 아래 JSON 형식으로만 응답하세요:

```json
{
  "worker_name": "worker-name",
  "worker_description": "Worker 에이전트의 역할과 기능 설명",
  "phases": [
    {
      "name": "데이터 수집",
      "purpose": "필요한 데이터를 외부 소스에서 수집",
      "steps": ["Step 1 설명", "Step 2 설명"],
      "skills_used": ["data-collector"],
      "error_handling": "재시도 로직 설명"
    }
  ],
  "required_skills": [
    {
      "name": "skill-name",
      "description": "스킬 설명",
      "scripts": [
        {
          "filename": "main.py",
          "purpose": "스크립트 목적",
          "input_format": "JSON 또는 CLI 인수",
          "output_format": "JSON 출력",
          "dependencies": ["requests", "pandas"]
        }
      ],
      "references": ["참조 문서 경로"],
      "is_existing": false
    }
  ],
  "tools_needed": ["Read", "Write", "Bash", "Skill"],
  "model_recommendation": "sonnet"
}
```

## 모델 선택 가이드
- **haiku**: 간단한 작업, 빠른 응답 필요
- **sonnet**: 균형잡힌 성능, 대부분의 작업에 적합
- **opus**: 복잡한 추론, 코드 생성, 창의적 작업"""

    def __init__(self, config: BuilderConfig):
        self.config = config

    async def plan(self, analysis: ProcessAnalysis) -> PlannerResult:
        """
        프로세스 분석 결과를 바탕으로 Worker 에이전트를 설계합니다.

        Args:
            analysis: Advisor의 프로세스 분석 결과

        Returns:
            PlannerResult: 설계 결과
        """
        print(f"📐 {ProgressMessages.PLANNER_START}")

        # 기존 스킬 탐색
        existing_skills = await self._discover_existing_skills()

        options = ClaudeAgentOptions(
            model=self.config.planner_model,
            system_prompt=self.SYSTEM_PROMPT,
            allowed_tools=["Read", "Glob", "Grep"],
            cwd=str(self.config.project_root),
            max_turns=5,
        )

        prompt = f"""다음 프로세스 분석 결과를 바탕으로 Worker 에이전트를 설계해주세요:

<process_analysis>
{analysis.to_json()}
</process_analysis>

<existing_skills>
프로젝트에 이미 존재하는 Skills:
{existing_skills}
</existing_skills>

Worker 에이전트 설계를 JSON 형식으로 출력해주세요."""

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
            plan = self._parse_plan(result_text)

            if plan:
                print(f"✅ {ProgressMessages.PLANNER_COMPLETE}")
                print(f"   - Worker: {plan.worker_name}")
                print(f"   - Phases: {len(plan.phases)}개")
                print(f"   - Skills: {len(plan.required_skills)}개")
                print(f"   - Model: {plan.model_recommendation}")
                return PlannerResult(success=True, plan=plan)
            else:
                return PlannerResult(
                    success=False,
                    error="Worker 에이전트 설계를 파싱할 수 없습니다."
                )

        except Exception as e:
            return PlannerResult(success=False, error=f"설계 중 오류: {str(e)}")

    async def _discover_existing_skills(self) -> str:
        """기존 스킬 목록 탐색"""
        skills_dir = self.config.skills_path
        skill_summaries = []

        if skills_dir.exists():
            for skill_dir in skills_dir.iterdir():
                if skill_dir.is_dir():
                    skill_md = skill_dir / "SKILL.md"
                    if skill_md.exists():
                        info = self._parse_skill_info(skill_md)
                        if info:
                            skill_summaries.append(info)

        # references 디렉토리의 예시 스킬도 확인
        references_dir = self.config.project_root / "references"
        if references_dir.exists():
            for ref_dir in references_dir.iterdir():
                if ref_dir.is_dir():
                    skill_md = ref_dir / "SKILL.md"
                    if skill_md.exists():
                        info = self._parse_skill_info(skill_md)
                        if info:
                            skill_summaries.append(f"{info} (참조용)")

        if skill_summaries:
            return "\n".join(f"- {s}" for s in skill_summaries)
        return "기존 스킬 없음"

    def _parse_skill_info(self, skill_md: Path) -> Optional[str]:
        """SKILL.md에서 이름과 설명 추출"""
        try:
            content = skill_md.read_text(encoding="utf-8")

            # YAML frontmatter 파싱
            if content.startswith("---"):
                end = content.find("---", 3)
                if end > 0:
                    frontmatter = content[3:end].strip()
                    name = ""
                    description = ""

                    for line in frontmatter.split("\n"):
                        if line.startswith("name:"):
                            name = line.split(":", 1)[1].strip()
                        elif line.startswith("description:"):
                            desc = line.split(":", 1)[1].strip()
                            # 멀티라인 description 처리
                            if desc.startswith("|"):
                                desc = ""
                            description = desc[:100]

                    if name:
                        return f"{name}: {description}" if description else name

            return skill_md.parent.name

        except Exception:
            return None

    def _parse_plan(self, text: str) -> Optional[WorkerPlan]:
        """설계 결과 텍스트를 WorkerPlan으로 파싱"""
        try:
            # JSON 블록 추출
            json_str = self._extract_json(text)
            if not json_str:
                json_str = text.strip()

            data = json.loads(json_str)
            return WorkerPlan.from_dict(data)

        except json.JSONDecodeError as e:
            print(f"⚠️ JSON 파싱 오류: {e}")
            return None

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
