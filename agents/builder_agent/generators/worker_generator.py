"""
Worker Generator - Worker 에이전트 Markdown 파일 생성
"""

from pathlib import Path
from typing import List

from ..config import BuilderConfig
from ..models import WorkerPlan, PhaseDefinition, SkillDefinition


class WorkerGenerator:
    """
    Worker 에이전트 Markdown 파일 생성기

    .claude/agents/{worker_name}.md 형식의 Subagent 파일을 생성합니다.
    """

    WORKER_TEMPLATE = '''---
name: {name}
description: |
  {description}
tools: {tools}
model: {model}
---

# {display_name}

## 역할

{role_description}
{guidelines_section}
## 워크플로우

{workflow_instructions}

## 사용 Skills

{skills_section}

## 에러 처리

{error_handling}

## 출력 형식

{output_format}

## 사용 예시

```
이 에이전트를 호출하려면 Task 도구를 사용하세요:

Task: {name}
Prompt: [작업 설명]
```
'''

    DATA_EXTRACTION_GUIDELINES = '''
## 데이터 추출 가이드라인

### 품목(품목 카테고리) vs 브랜드명/제품명 구분

데이터에서 품목을 추출할 때 **브랜드명, 상표명, 형용사적 제품명은 제외**하고 순수한 품목 카테고리만 추출해야 합니다.

**올바른 예시**:
- "까메오 막걸리" → 품목: **막걸리** (까메오는 브랜드명)
- "풀무원 두부" → 품목: **두부** (풀무원은 회사/브랜드명)
- "비비고 만두" → 품목: **만두** (비비고는 브랜드명)
- "청정원 고추장" → 품목: **고추장** (청정원은 브랜드명)
- "CJ 햇반" → 품목: **즉석밥** (CJ는 회사명, 햇반은 브랜드명)
- "농심 신라면" → 품목: **라면** (농심은 회사명, 신라면은 브랜드명)

**잘못된 예시**:
- ❌ 품목: "까메오 막걸리" (브랜드명 포함됨)
- ❌ 품목: "풀무원 두부" (브랜드명 포함됨)
- ❌ 품목: "햇반" (브랜드명을 품목으로 오인)

**품목 판별 규칙**:
1. 고유명사(회사명, 브랜드명, 상표명)는 품목에서 제외
2. 품목은 일반명사 형태의 식품/제품 카테고리여야 함
3. HS CODE와 매칭 가능한 일반적인 품목명 사용
4. 의심스러운 경우 해당 단어가 다른 회사에서도 사용할 수 있는 일반명사인지 확인
'''

    def __init__(self, config: BuilderConfig):
        self.config = config

    async def create_worker(self, plan: WorkerPlan) -> Path:
        """
        Worker 에이전트 Markdown 파일을 생성합니다.

        Args:
            plan: Worker 설계 계획

        Returns:
            Path: 생성된 파일 경로
        """
        # 도구 목록 문자열
        tools_str = ", ".join(plan.tools_needed)

        # 워크플로우 섹션
        workflow_instructions = self._build_workflow_section(plan.phases)

        # Skills 섹션
        skills_section = self._build_skills_section(plan.required_skills)

        # 에러 처리 섹션
        error_handling = self._build_error_handling_section(plan.phases)

        # 출력 형식 섹션
        output_format = self._build_output_format_section(plan)

        # 가이드라인 섹션 (데이터 추출 관련 Worker인 경우)
        guidelines_section = self._build_guidelines_section(plan)

        content = self.WORKER_TEMPLATE.format(
            name=plan.worker_name,
            description=plan.worker_description.replace("\n", "\n  "),
            tools=tools_str,
            model=plan.model_recommendation,
            display_name=self._to_display_name(plan.worker_name),
            role_description=plan.worker_description,
            guidelines_section=guidelines_section,
            workflow_instructions=workflow_instructions,
            skills_section=skills_section,
            error_handling=error_handling,
            output_format=output_format,
        )

        # 파일 저장
        output_path = self.config.agents_path / f"{plan.worker_name}.md"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")

        return output_path

    def _build_workflow_section(self, phases: List[PhaseDefinition]) -> str:
        """워크플로우 섹션 생성"""
        lines = []

        for i, phase in enumerate(phases, 1):
            lines.append(f"### Phase {i}: {phase.name}")
            lines.append("")
            lines.append(f"**목적**: {phase.purpose}")
            lines.append("")

            if phase.steps:
                lines.append("**단계**:")
                for j, step in enumerate(phase.steps, 1):
                    lines.append(f"{j}. {step}")
                lines.append("")

            if phase.skills_used:
                lines.append(f"**사용 Skills**: {', '.join(phase.skills_used)}")
                lines.append("")

        return "\n".join(lines)

    def _build_skills_section(self, skills: List[SkillDefinition]) -> str:
        """Skills 섹션 생성"""
        if not skills:
            return "이 Worker는 별도의 Skills를 사용하지 않습니다."

        lines = []

        for skill in skills:
            status = "(기존)" if skill.is_existing else "(신규)"
            lines.append(f"### {skill.name} {status}")
            lines.append("")
            lines.append(skill.description)
            lines.append("")

            if skill.scripts:
                lines.append("**스크립트**:")
                for script in skill.scripts:
                    lines.append(f"- `{script.filename}`: {script.purpose}")
                lines.append("")

        return "\n".join(lines)

    def _build_error_handling_section(self, phases: List[PhaseDefinition]) -> str:
        """에러 처리 섹션 생성"""
        lines = [
            "각 Phase에서 오류 발생 시 다음과 같이 처리합니다:",
            "",
        ]

        has_custom_handling = False
        for phase in phases:
            if phase.error_handling:
                lines.append(f"- **{phase.name}**: {phase.error_handling}")
                has_custom_handling = True

        if not has_custom_handling:
            lines.extend([
                "- 오류 발생 시 최대 3회까지 재시도",
                "- 재시도 실패 시 오류 메시지와 함께 중단",
                "- 부분 성공 결과는 가능한 반환",
            ])

        return "\n".join(lines)

    def _build_output_format_section(self, plan: WorkerPlan) -> str:
        """출력 형식 섹션 생성"""
        return """작업 완료 시 다음 형식으로 결과를 반환합니다:

```json
{
  "success": true,
  "result": {
    // 작업 결과 데이터
  },
  "artifacts": [
    // 생성된 파일 목록 (있는 경우)
  ],
  "summary": "작업 완료 요약"
}
```

오류 발생 시:

```json
{
  "success": false,
  "error": "오류 메시지",
  "partial_result": {
    // 부분 결과 (있는 경우)
  }
}
```"""

    def _to_display_name(self, name: str) -> str:
        """kebab-case를 Title Case로 변환"""
        return " ".join(word.capitalize() for word in name.split("-"))

    def _build_guidelines_section(self, plan: WorkerPlan) -> str:
        """가이드라인 섹션 생성 (필요한 경우에만)"""
        # 데이터 추출/처리 관련 키워드 확인
        extraction_keywords = [
            "추출", "extract", "수집", "collect", "파싱", "parse",
            "품목", "product", "데이터", "data", "신청서", "application",
            "문서", "document", "분석", "analyze", "처리", "process",
            "pdf", "ocr", "스크래핑", "scrape", "크롤링", "crawl"
        ]

        desc_lower = plan.worker_description.lower()
        name_lower = plan.worker_name.lower()

        # Phase 단계 설명에서도 키워드 확인
        phase_text = " ".join(
            f"{p.name} {p.purpose} {' '.join(p.steps)}"
            for p in plan.phases
        ).lower()

        combined_text = f"{desc_lower} {name_lower} {phase_text}"

        # 데이터 추출 관련 Worker인 경우 가이드라인 포함
        if any(kw in combined_text for kw in extraction_keywords):
            return self.DATA_EXTRACTION_GUIDELINES

        return ""
