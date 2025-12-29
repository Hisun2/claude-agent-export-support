"""
Worker Builder 서브에이전트 - Worker 에이전트 및 Skills 생성
"""

from pathlib import Path
from typing import List

from ..config import BuilderConfig, ProgressMessages
from ..models import (
    WorkerPlan,
    WorkerBuilderResult,
    BuilderOutput,
    SkillPath,
    ValidationResults,
)
from ..generators.worker_generator import WorkerGenerator
from ..generators.skill_generator import SkillGenerator


class WorkerBuilderSubagent:
    """
    워커 에이전트 생성 서브에이전트

    역할:
    - Planner의 설계에 따라 Worker 에이전트 생성
    - 필요한 Skills 생성 (skill-creator 스킬 활용)
    - 생성된 출력물 검증
    """

    def __init__(self, config: BuilderConfig):
        self.config = config
        self.worker_generator = WorkerGenerator(config)
        self.skill_generator = SkillGenerator(config)

    async def build(self, plan: WorkerPlan) -> WorkerBuilderResult:
        """
        Worker 에이전트와 Skills를 생성합니다.

        Args:
            plan: Planner의 Worker 설계

        Returns:
            WorkerBuilderResult: 생성 결과
        """
        print(f"🔨 {ProgressMessages.BUILDER_START}")

        try:
            # Step 1: Skills 먼저 생성 (Worker가 의존할 수 있음)
            print(f"   ⚙️ {ProgressMessages.BUILDER_CREATING_SKILLS}")
            skills_created = await self._create_skills(plan)

            # Step 2: Worker 에이전트 Markdown 생성
            print(f"   📝 {ProgressMessages.BUILDER_CREATING_WORKER}")
            worker_path = await self.worker_generator.create_worker(plan)

            # Step 3: 출력물 검증
            print(f"   🔍 {ProgressMessages.BUILDER_VALIDATING}")
            validation = await self._validate_outputs(worker_path, skills_created)

            output = BuilderOutput(
                worker_agent_path=str(worker_path),
                skills_created=skills_created,
                validation_results=validation,
            )

            if validation.is_valid:
                print(f"✅ {ProgressMessages.BUILDER_COMPLETE}")
            else:
                print(f"⚠️ 검증 경고: {len(validation.warnings)}개")
                if validation.errors:
                    print(f"❌ 검증 오류: {len(validation.errors)}개")

            return WorkerBuilderResult(success=True, output=output)

        except Exception as e:
            return WorkerBuilderResult(success=False, error=f"생성 중 오류: {str(e)}")

    async def _create_skills(self, plan: WorkerPlan) -> List[SkillPath]:
        """필요한 Skills 생성"""
        skills_created = []

        for skill_def in plan.required_skills:
            # 이미 존재하는 스킬은 건너뜀
            if skill_def.is_existing:
                print(f"      ⏭️ {skill_def.name} (기존 스킬 재사용)")
                continue

            try:
                print(f"      📦 {skill_def.name} 생성 중...")
                skill_path = await self.skill_generator.create_skill(skill_def)
                skills_created.append(skill_path)
                print(f"      ✅ {skill_def.name} 생성 완료")

            except Exception as e:
                print(f"      ⚠️ {skill_def.name} 생성 실패: {e}")
                # 스킬 생성 실패해도 계속 진행

        return skills_created

    async def _validate_outputs(
        self,
        worker_path: Path,
        skills: List[SkillPath],
    ) -> ValidationResults:
        """생성된 출력물 검증"""
        errors = []
        warnings = []

        # Worker 에이전트 검증
        worker_validation = self._validate_worker(worker_path)
        errors.extend(worker_validation["errors"])
        warnings.extend(worker_validation["warnings"])

        # Skills 검증
        for skill in skills:
            skill_validation = self._validate_skill(skill)
            errors.extend(skill_validation["errors"])
            warnings.extend(skill_validation["warnings"])

        return ValidationResults(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
        )

    def _validate_worker(self, worker_path: Path) -> dict:
        """Worker 에이전트 파일 검증"""
        errors = []
        warnings = []

        if not worker_path.exists():
            errors.append(f"Worker 파일이 생성되지 않음: {worker_path}")
            return {"errors": errors, "warnings": warnings}

        try:
            content = worker_path.read_text(encoding="utf-8")

            # YAML frontmatter 확인
            if not content.startswith("---"):
                errors.append("Worker 파일에 YAML frontmatter가 없음")
            else:
                # frontmatter 내용 검증
                end = content.find("---", 3)
                if end > 0:
                    frontmatter = content[3:end]

                    if "name:" not in frontmatter:
                        errors.append("Worker에 'name' 필드 누락")

                    if "description:" not in frontmatter:
                        errors.append("Worker에 'description' 필드 누락")

                    if "tools:" not in frontmatter:
                        warnings.append("Worker에 'tools' 필드 누락")

                    if "model:" not in frontmatter:
                        warnings.append("Worker에 'model' 필드 누락 (기본값 사용)")

            # 본문 확인
            if "# " not in content:
                warnings.append("Worker 본문에 제목 없음")

        except Exception as e:
            errors.append(f"Worker 파일 읽기 오류: {e}")

        return {"errors": errors, "warnings": warnings}

    def _validate_skill(self, skill: SkillPath) -> dict:
        """Skill 디렉토리 검증"""
        errors = []
        warnings = []

        skill_dir = Path(skill.path)

        # SKILL.md 확인
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"SKILL.md 없음: {skill.name}")
        else:
            try:
                content = skill_md.read_text(encoding="utf-8")

                if not content.startswith("---"):
                    errors.append(f"{skill.name}: YAML frontmatter 없음")

            except Exception as e:
                errors.append(f"{skill.name}: SKILL.md 읽기 오류: {e}")

        # scripts 디렉토리 확인
        scripts_dir = skill_dir / "scripts"
        if not scripts_dir.exists():
            warnings.append(f"{skill.name}: scripts 디렉토리 없음")
        else:
            # Python 파일 확인
            py_files = list(scripts_dir.glob("*.py"))
            if not py_files:
                warnings.append(f"{skill.name}: scripts에 Python 파일 없음")

        return {"errors": errors, "warnings": warnings}
