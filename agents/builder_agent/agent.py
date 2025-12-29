"""
Builder Agent - 메인 에이전트 클래스

비즈니스 프로세스 설명을 입력받아 Worker 에이전트와 Skills를 자동 생성합니다.
"""

import asyncio
from typing import Optional
from datetime import datetime

from .config import BuilderConfig
from .models import (
    ProcessAnalysis,
    WorkerPlan,
    BuilderOutput,
    BuilderResult,
)
from .subagents import (
    AdvisorSubagent,
    PlannerSubagent,
    WorkerBuilderSubagent,
)


class BuilderAgent:
    """
    Builder Agent - Worker 에이전트와 Skills 자동 생성

    워크플로우:
    1. Advisor: 프로세스 분석, 비효율 식별, 개선안 제안
    2. Planner: Worker 에이전트 구조 설계, 필요 Skills 식별
    3. Worker Builder: Worker .md 파일 생성, Skills 생성

    출력:
    - Worker Agent: .claude/agents/{worker_name}.md
    - Skills: .claude/skills/{skill_name}/

    Usage:
        from agents.builder_agent import BuilderAgent

        agent = BuilderAgent()
        result = await agent.build("프로세스 설명")

        if result.success:
            print(f"Worker: {result.output.worker_agent_path}")
    """

    def __init__(self, config: Optional[BuilderConfig] = None):
        """
        Builder Agent 초기화

        Args:
            config: BuilderConfig 인스턴스 (없으면 기본값 사용)
        """
        self.config = config or BuilderConfig()

        # 서브에이전트 초기화
        self.advisor = AdvisorSubagent(self.config)
        self.planner = PlannerSubagent(self.config)
        self.worker_builder = WorkerBuilderSubagent(self.config)

    async def build(self, process_description: str) -> BuilderResult:
        """
        비즈니스 프로세스 설명으로부터 Worker 에이전트를 생성합니다.

        Args:
            process_description: 자연어로 작성된 비즈니스 프로세스 설명

        Returns:
            BuilderResult: 생성 결과 (analysis, plan, output 포함)
        """
        start_time = datetime.now()

        print("\n" + "=" * 60)
        print("🚀 Builder Agent 시작")
        print("=" * 60)
        print(f"\n📝 입력 프로세스:\n{process_description[:200]}...")
        print("\n" + "-" * 60)

        # 디렉토리 준비
        self.config.ensure_directories()

        # Phase 1: 프로세스 분석
        print("\n[Phase 1/3] 프로세스 분석")
        print("-" * 40)

        advisor_result = await self.advisor.analyze(process_description)

        if not advisor_result.success:
            return BuilderResult(
                success=False,
                error=f"프로세스 분석 실패: {advisor_result.error}",
            )

        analysis = advisor_result.analysis
        print(f"\n📊 분석 결과:")
        print(f"   - 프로세스 단계: {len(analysis.identified_steps)}개")
        print(f"   - 비효율 요소: {len(analysis.inefficiencies)}개")
        print(f"   - 개선 제안: {len(analysis.improvement_suggestions)}개")
        print(f"   - 필요 기능: {', '.join(analysis.required_capabilities[:3])}...")

        # Phase 2: Worker 에이전트 설계
        print("\n[Phase 2/3] Worker 에이전트 설계")
        print("-" * 40)

        planner_result = await self.planner.plan(analysis)

        if not planner_result.success:
            return BuilderResult(
                success=False,
                analysis=analysis,
                error=f"에이전트 설계 실패: {planner_result.error}",
            )

        plan = planner_result.plan
        print(f"\n📐 설계 결과:")
        print(f"   - Worker 이름: {plan.worker_name}")
        print(f"   - Phase 수: {len(plan.phases)}개")
        print(f"   - 필요 Skills: {len(plan.required_skills)}개")
        new_skills = [s for s in plan.required_skills if not s.is_existing]
        existing_skills = [s for s in plan.required_skills if s.is_existing]
        if new_skills:
            print(f"     - 신규 생성: {len(new_skills)}개")
        if existing_skills:
            print(f"     - 기존 재사용: {len(existing_skills)}개")
        print(f"   - 사용 도구: {', '.join(plan.tools_needed)}")
        print(f"   - 모델: {plan.model_recommendation}")

        # Phase 3: Worker 에이전트 및 Skills 생성
        print("\n[Phase 3/3] Worker 에이전트 생성")
        print("-" * 40)

        builder_result = await self.worker_builder.build(plan)

        if not builder_result.success:
            return BuilderResult(
                success=False,
                analysis=analysis,
                plan=plan,
                error=f"에이전트 생성 실패: {builder_result.error}",
            )

        output = builder_result.output

        # 완료 보고
        elapsed = (datetime.now() - start_time).total_seconds()

        print("\n" + "=" * 60)
        print("✅ Builder Agent 완료!")
        print("=" * 60)

        print(f"\n📁 생성된 파일:")
        print(f"   Worker: {output.worker_agent_path}")

        if output.skills_created:
            print(f"\n   Skills:")
            for skill in output.skills_created:
                print(f"   - {skill.name}: {skill.path}")

        if output.validation_results:
            validation = output.validation_results
            if validation.is_valid:
                print(f"\n✅ 검증 통과")
            else:
                if validation.errors:
                    print(f"\n❌ 검증 오류:")
                    for err in validation.errors:
                        print(f"   - {err}")
                if validation.warnings:
                    print(f"\n⚠️ 검증 경고:")
                    for warn in validation.warnings:
                        print(f"   - {warn}")

        print(f"\n⏱️ 소요 시간: {elapsed:.1f}초")

        print("\n🚀 사용 방법:")
        print(f"   Task 도구로 Worker 호출:")
        print(f"   - subagent_type: {plan.worker_name}")
        print(f"   - prompt: [작업 설명]")

        return BuilderResult(
            success=True,
            analysis=analysis,
            plan=plan,
            output=output,
        )

    async def analyze_only(self, process_description: str) -> BuilderResult:
        """
        프로세스 분석만 수행합니다 (에이전트 생성 없음).

        Args:
            process_description: 프로세스 설명

        Returns:
            BuilderResult: 분석 결과만 포함
        """
        advisor_result = await self.advisor.analyze(process_description)

        if not advisor_result.success:
            return BuilderResult(
                success=False,
                error=f"분석 실패: {advisor_result.error}",
            )

        return BuilderResult(
            success=True,
            analysis=advisor_result.analysis,
        )

    async def plan_only(
        self, process_description: str
    ) -> BuilderResult:
        """
        프로세스 분석과 설계까지만 수행합니다 (에이전트 생성 없음).

        Args:
            process_description: 프로세스 설명

        Returns:
            BuilderResult: 분석과 설계 결과 포함
        """
        # 분석
        advisor_result = await self.advisor.analyze(process_description)

        if not advisor_result.success:
            return BuilderResult(
                success=False,
                error=f"분석 실패: {advisor_result.error}",
            )

        # 설계
        planner_result = await self.planner.plan(advisor_result.analysis)

        if not planner_result.success:
            return BuilderResult(
                success=False,
                analysis=advisor_result.analysis,
                error=f"설계 실패: {planner_result.error}",
            )

        return BuilderResult(
            success=True,
            analysis=advisor_result.analysis,
            plan=planner_result.plan,
        )


# 편의 함수
async def build_worker(
    process_description: str,
    config: Optional[BuilderConfig] = None,
) -> BuilderResult:
    """
    Worker 에이전트 생성 헬퍼 함수

    Args:
        process_description: 프로세스 설명
        config: 설정 (선택)

    Returns:
        BuilderResult
    """
    agent = BuilderAgent(config)
    return await agent.build(process_description)
