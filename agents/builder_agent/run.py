#!/usr/bin/env python3
"""
Builder Agent - CLI 엔트리포인트

비즈니스 프로세스 설명을 입력받아 Worker 에이전트와 Skills를 자동 생성합니다.

Usage:
    uv run agents/builder_agent/run.py "프로세스 설명"
    uv run agents/builder_agent/run.py --interactive
    uv run agents/builder_agent/run.py --analyze-only "프로세스 설명"
    uv run agents/builder_agent/run.py --plan-only "프로세스 설명"

Examples:
    # 시장 조사 에이전트 생성
    uv run agents/builder_agent/run.py "1. Statista에서 시장 데이터 수집 2. CAGR 계산 3. 한글 보고서 생성"

    # 대화형 모드
    uv run agents/builder_agent/run.py -i
"""

import asyncio
import sys
import argparse
from pathlib import Path

# 프로젝트 루트 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from agents.builder_agent.agent import BuilderAgent
from agents.builder_agent.config import BuilderConfig


def parse_args():
    """명령줄 인수 파싱"""
    parser = argparse.ArgumentParser(
        description="Builder Agent - Worker 에이전트 자동 생성",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  # 직접 프로세스 설명 입력
  uv run agents/builder_agent/run.py "1. 데이터 수집 2. 분석 3. 보고서"

  # 대화형 모드
  uv run agents/builder_agent/run.py --interactive

  # 분석만 수행 (에이전트 생성 없음)
  uv run agents/builder_agent/run.py --analyze-only "프로세스 설명"
        """
    )

    parser.add_argument(
        "description",
        nargs="?",
        help="비즈니스 프로세스 설명"
    )

    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="대화형 모드"
    )

    parser.add_argument(
        "--analyze-only", "-a",
        action="store_true",
        help="프로세스 분석만 수행 (에이전트 생성 없음)"
    )

    parser.add_argument(
        "--plan-only", "-p",
        action="store_true",
        help="분석과 설계까지만 수행 (에이전트 생성 없음)"
    )

    parser.add_argument(
        "--output-dir", "-o",
        type=str,
        default=None,
        help="에이전트 출력 디렉토리 (기본: .claude/agents)"
    )

    parser.add_argument(
        "--skills-dir", "-s",
        type=str,
        default=None,
        help="스킬 출력 디렉토리 (기본: .claude/skills)"
    )

    parser.add_argument(
        "--project-root", "-r",
        type=str,
        default=None,
        help="프로젝트 루트 디렉토리"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="디버그 모드"
    )

    return parser.parse_args()


async def interactive_mode(agent: BuilderAgent):
    """대화형 모드"""
    print("\n" + "=" * 60)
    print("🤖 Builder Agent - 대화형 모드")
    print("=" * 60)
    print("\n비즈니스 프로세스를 설명해주세요.")
    print("여러 줄 입력 후 빈 줄을 입력하면 제출됩니다.")
    print("종료하려면 'exit' 또는 'quit'을 입력하세요.\n")

    while True:
        try:
            print("-" * 40)
            print("📝 프로세스 설명 (빈 줄로 제출):")

            lines = []
            while True:
                try:
                    line = input()
                except EOFError:
                    break

                if line.lower() in ("exit", "quit", "q"):
                    print("\n👋 종료합니다.")
                    return

                if not line:
                    break

                lines.append(line)

            if not lines:
                continue

            description = "\n".join(lines)

            # 빌드 실행
            result = await agent.build(description)

            if result.success:
                print("\n" + "=" * 60)
                print("🎉 Worker 에이전트가 성공적으로 생성되었습니다!")
                print("=" * 60)

                if result.output:
                    print(f"\n📄 Worker 파일: {result.output.worker_agent_path}")

                    if result.output.skills_created:
                        print("\n📦 생성된 Skills:")
                        for skill in result.output.skills_created:
                            print(f"   - {skill.name}")

                print("\n다른 프로세스를 입력하거나 'exit'으로 종료하세요.\n")

            else:
                print(f"\n❌ 생성 실패: {result.error}")
                print("\n다시 시도하거나 'exit'으로 종료하세요.\n")

        except KeyboardInterrupt:
            print("\n\n👋 종료합니다.")
            break


async def main():
    """메인 함수"""
    args = parse_args()

    # 설정 구성
    config = BuilderConfig()

    if args.project_root:
        config.project_root = Path(args.project_root)

    if args.output_dir:
        config.agents_output_dir = args.output_dir

    if args.skills_dir:
        config.skills_output_dir = args.skills_dir

    agent = BuilderAgent(config)

    # 대화형 모드
    if args.interactive:
        await interactive_mode(agent)
        return

    # 프로세스 설명 필요
    if not args.description:
        print("오류: 프로세스 설명이 필요합니다.")
        print("\n사용법:")
        print('  uv run agents/builder_agent/run.py "프로세스 설명"')
        print("  uv run agents/builder_agent/run.py --interactive")
        sys.exit(1)

    # 분석만 수행
    if args.analyze_only:
        print("\n📋 프로세스 분석 모드")
        result = await agent.analyze_only(args.description)

        if result.success and result.analysis:
            print("\n분석 결과:")
            print(result.analysis.to_json())
            sys.exit(0)
        else:
            print(f"\n분석 실패: {result.error}")
            sys.exit(1)

    # 설계까지만 수행
    if args.plan_only:
        print("\n📐 설계 모드")
        result = await agent.plan_only(args.description)

        if result.success and result.plan:
            print("\n설계 결과:")
            print(result.plan.to_json())
            sys.exit(0)
        else:
            print(f"\n설계 실패: {result.error}")
            sys.exit(1)

    # 전체 빌드 실행
    result = await agent.build(args.description)

    if result.success:
        print("\n✅ Worker 에이전트 생성 완료!")
        if result.output:
            print(f"   Worker: {result.output.worker_agent_path}")
        sys.exit(0)
    else:
        print(f"\n❌ 생성 실패: {result.error}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
