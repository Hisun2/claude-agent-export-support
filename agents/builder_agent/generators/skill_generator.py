"""
Skill Generator - Skills 생성 (skill-creator 스킬 활용)
"""

from pathlib import Path
from typing import List

from ..config import BuilderConfig
from ..models import SkillDefinition, SkillPath, ScriptDefinition


class SkillGenerator:
    """
    Skills 생성기

    document-skills:skill-creator 스킬을 활용하여
    .claude/skills/{skill_name}/ 디렉토리에 Skill을 생성합니다.
    """

    SKILL_TEMPLATE = '''---
name: {name}
description: |
  {description}
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Builder Agent"
  category: "{category}"
---

# {display_name}

{description}

## 사용 시점

{when_to_use}

## 지원 기능

{capabilities}

## 사용법

```bash
uv run scripts/{main_script} [arguments]
```

## 입력 형식

{input_format}

## 출력 형식

```json
{{
  "success": true,
  "result": {{
    // 결과 데이터
  }}
}}
```

## 예시

```bash
# 기본 사용
uv run scripts/{main_script} "example_input"
```

## 오류 처리

스크립트 실행 중 오류가 발생하면 다음 형식으로 반환됩니다:

```json
{{
  "success": false,
  "error": "오류 메시지"
}}
```
'''

    SCRIPT_TEMPLATE = '''#!/usr/bin/env python3
"""
{skill_name} - {script_purpose}

Usage:
    uv run {filename} [arguments]
"""

import sys
import json
from typing import Any, Dict


def main(args: list) -> Dict[str, Any]:
    """
    메인 함수

    Args:
        args: 명령줄 인수

    Returns:
        결과 딕셔너리
    """
    try:
        # TODO: 실제 로직 구현
        # 입력 파싱
        if not args:
            return {{"success": False, "error": "인수가 필요합니다"}}

        input_data = args[0]

        # 처리 로직
        result = {{
            "input": input_data,
            "processed": True,
            # 추가 결과 필드
        }}

        return {{"success": True, "result": result}}

    except Exception as e:
        return {{"success": False, "error": str(e)}}


if __name__ == "__main__":
    result = main(sys.argv[1:])
    print(json.dumps(result, ensure_ascii=False, indent=2))
'''

    def __init__(self, config: BuilderConfig):
        self.config = config

    async def create_skill(self, skill_def: SkillDefinition) -> SkillPath:
        """
        Skill을 생성합니다.

        템플릿 기반으로 직접 생성합니다.

        Args:
            skill_def: Skill 정의

        Returns:
            SkillPath: 생성된 Skill 경로
        """
        skill_dir = self.config.skills_path / skill_def.name

        # 템플릿 기반 직접 생성
        await self._create_from_template(skill_def)

        return SkillPath(name=skill_def.name, path=str(skill_dir))

    async def _create_from_template(self, skill_def: SkillDefinition):
        """템플릿을 사용하여 Skill 생성"""
        skill_dir = self.config.skills_path / skill_def.name

        # 디렉토리 생성
        skill_dir.mkdir(parents=True, exist_ok=True)
        scripts_dir = skill_dir / "scripts"
        scripts_dir.mkdir(exist_ok=True)
        references_dir = skill_dir / "references"
        references_dir.mkdir(exist_ok=True)
        assets_dir = skill_dir / "assets"
        assets_dir.mkdir(exist_ok=True)

        # SKILL.md 생성
        main_script = (
            skill_def.scripts[0].filename if skill_def.scripts else "main.py"
        )

        capabilities = "\n".join(
            f"- {s.purpose}" for s in skill_def.scripts
        ) if skill_def.scripts else "- 기본 기능"

        skill_content = self.SKILL_TEMPLATE.format(
            name=skill_def.name,
            description=skill_def.description,
            display_name=self._to_display_name(skill_def.name),
            category=self._infer_category(skill_def),
            when_to_use=f"{skill_def.description}이 필요할 때 사용합니다.",
            capabilities=capabilities,
            main_script=main_script,
            input_format="CLI 인수 또는 JSON 문자열",
        )

        skill_md = skill_dir / "SKILL.md"
        skill_md.write_text(skill_content, encoding="utf-8")

        # 스크립트 생성
        for script in skill_def.scripts:
            await self._create_script(scripts_dir, skill_def.name, script)

        # 기본 스크립트가 없으면 main.py 생성
        if not skill_def.scripts:
            default_script = ScriptDefinition(
                filename="main.py",
                purpose=skill_def.description,
                input_format="CLI arguments",
                output_format="JSON",
            )
            await self._create_script(scripts_dir, skill_def.name, default_script)

    async def _create_script(
        self,
        scripts_dir: Path,
        skill_name: str,
        script: ScriptDefinition,
    ):
        """스크립트 파일 생성"""
        content = self.SCRIPT_TEMPLATE.format(
            skill_name=skill_name,
            script_purpose=script.purpose,
            filename=script.filename,
        )

        script_path = scripts_dir / script.filename
        script_path.write_text(content, encoding="utf-8")

    def _format_scripts(self, scripts: List[ScriptDefinition]) -> str:
        """스크립트 정의를 문자열로 포맷"""
        if not scripts:
            return "- main.py: 기본 실행 스크립트"

        lines = []
        for script in scripts:
            lines.append(f"- {script.filename}: {script.purpose}")
            lines.append(f"  입력: {script.input_format}")
            lines.append(f"  출력: {script.output_format}")
            if script.dependencies:
                lines.append(f"  의존성: {', '.join(script.dependencies)}")

        return "\n".join(lines)

    def _to_display_name(self, name: str) -> str:
        """kebab-case를 Title Case로 변환"""
        return " ".join(word.capitalize() for word in name.split("-"))

    def _infer_category(self, skill_def: SkillDefinition) -> str:
        """스킬 카테고리 추론"""
        name_lower = skill_def.name.lower()
        desc_lower = skill_def.description.lower()

        if any(w in name_lower or w in desc_lower for w in ["scrape", "crawl", "collect"]):
            return "data-collection"
        elif any(w in name_lower or w in desc_lower for w in ["calculate", "compute", "analysis"]):
            return "data-analysis"
        elif any(w in name_lower or w in desc_lower for w in ["report", "generate", "create"]):
            return "reporting"
        elif any(w in name_lower or w in desc_lower for w in ["parse", "transform", "convert"]):
            return "data-transformation"
        else:
            return "utility"
