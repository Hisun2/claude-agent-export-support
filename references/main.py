"""
Market Size Agent - Claude Agent SDK Implementation
LangChain 의존성 없이 Claude Agent SDK를 사용한 시장 조사 에이전트

Usage:
    uv run main.py                          # 대화형 모드
    uv run main.py "한국의 커피 시장"        # 자연어 입력
    uv run main.py Coffee "South Korea"      # 시장과 지역 직접 지정
"""

import asyncio
import sys
import os
import logging
import json
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional

# 환경변수 로드
from dotenv import load_dotenv
load_dotenv()

# Claude Agent SDK import
try:
    from claude_agent_sdk import (
        query,
        ClaudeAgentOptions,
        AssistantMessage,
        SystemMessage,
        ResultMessage,
        TextBlock,
        ToolUseBlock,
        ToolResultBlock,
    )
except ImportError:
    print("=" * 60)
    print("오류: claude-agent-sdk가 설치되지 않았습니다.")
    print("설치 방법: pip install claude-agent-sdk")
    print("=" * 60)
    sys.exit(1)

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# 프로젝트 루트 경로
PROJECT_ROOT = Path(__file__).parent


def format_sdk_message(message) -> Optional[str]:
    """
    SDK 메시지를 사람이 읽기 쉬운 형태로 포맷팅.

    Args:
        message: SDK 메시지 객체

    Returns:
        포맷팅된 문자열 또는 None (출력하지 않을 경우)
    """
    # SystemMessage - 초기화 정보 (생략)
    if isinstance(message, SystemMessage):
        if message.subtype == 'init':
            return None  # 초기화 메시지는 생략
        return f"[시스템] {message.subtype}"

    # AssistantMessage - Claude 응답
    if isinstance(message, AssistantMessage):
        output_parts = []
        for block in message.content:
            if isinstance(block, TextBlock):
                # 텍스트 블록 - 주요 응답
                output_parts.append(block.text)
            elif isinstance(block, ToolUseBlock):
                # 도구 사용 - 간결하게 표시
                tool_name = block.name
                if tool_name == "Bash":
                    cmd = block.input.get('command', '')
                    desc = block.input.get('description', '')
                    if desc:
                        output_parts.append(f"\n🔧 [{tool_name}] {desc}")
                    else:
                        output_parts.append(f"\n🔧 [{tool_name}] {cmd[:80]}...")
                elif tool_name == "TodoWrite":
                    # TodoWrite는 진행 상황만 간략히 표시
                    todos = block.input.get('todos', [])
                    in_progress = [t for t in todos if t.get('status') == 'in_progress']
                    completed = [t for t in todos if t.get('status') == 'completed']
                    if in_progress:
                        output_parts.append(f"\n📋 진행 중: {in_progress[0].get('content', '')}")
                    if completed:
                        output_parts.append(f"   ✅ 완료: {len(completed)}개 작업")
                elif tool_name in ["Read", "Write", "Edit"]:
                    # 파일 작업
                    file_path = block.input.get('file_path', '')
                    if file_path:
                        filename = Path(file_path).name
                        output_parts.append(f"\n📄 [{tool_name}] {filename}")
                elif tool_name == "Skill":
                    skill = block.input.get('skill', '')
                    output_parts.append(f"\n⚡ [Skill] {skill}")
                else:
                    output_parts.append(f"\n🔧 [{tool_name}]")

        if output_parts:
            return "".join(output_parts)
        return None

    # ToolResultBlock 처리 (UserMessage 내부)
    if hasattr(message, 'content') and isinstance(message.content, list):
        for block in message.content:
            if isinstance(block, ToolResultBlock):
                # 도구 결과는 성공/실패만 간략히
                if block.is_error:
                    return f"   ❌ 오류: {str(block.content)[:100]}"
                # 성공한 결과 중 중요한 것만 표시
                content = str(block.content)
                if "File created" in content or "successfully" in content:
                    return f"   ✅ {content[:100]}"
                return None  # 일반 결과는 생략

    # ResultMessage - 최종 결과
    if isinstance(message, ResultMessage):
        duration_sec = message.duration_ms / 1000
        cost = message.total_cost_usd
        turns = message.num_turns

        result_text = message.result if hasattr(message, 'result') else ''

        output = f"\n{'='*80}\n"
        output += f"📊 실행 완료\n"
        output += f"   소요 시간: {duration_sec:.1f}초 | 턴 수: {turns} | 비용: ${cost:.4f}\n"
        output += f"{'='*80}\n"

        if result_text:
            output += f"\n{result_text}\n"

        return output

    # 기타 메시지
    return None


def check_environment():
    """환경 설정 확인."""
    errors = []

    # API 키 확인
    if not os.getenv("ANTHROPIC_API_KEY"):
        errors.append("ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")

    # 스킬 디렉토리 확인
    skills_dir = PROJECT_ROOT / ".claude" / "skills"
    if not skills_dir.exists():
        errors.append(f"스킬 디렉토리가 없습니다: {skills_dir}")

    # 스크립트 디렉토리 확인
    scripts_dir = PROJECT_ROOT / "scripts"
    if not scripts_dir.exists():
        errors.append(f"스크립트 디렉토리가 없습니다: {scripts_dir}")

    return errors


def create_market_research_prompt(market: str, region: str, compare_with_korea: bool = True) -> str:
    """시장 조사 프롬프트 생성."""

    base_prompt = f"""
{region}의 {market} 시장에 대한 종합 시장조사 보고서를 작성해주세요.

## 작업 순서

### 1단계: 데이터 수집 (statista-scraper 스킬 사용)
- {region}의 {market} 시장 데이터를 수집하세요
- 다음 Bash 명령을 실행하세요:
  ```bash
  uv run scripts/scrape.py "{market}" "{region}"
  ```
- 출력에서 JSON 데이터를 파싱하세요 (--- JSON OUTPUT --- 이후의 JSON)
"""

    if compare_with_korea and region.lower() != "south korea":
        base_prompt += f"""
- 비교를 위해 한국(South Korea)의 {market} 시장 데이터도 수집하세요:
  ```bash
  uv run scripts/scrape.py "{market}" "South Korea"
  ```
"""

    base_prompt += f"""
### 2단계: 데이터 분석 (calculator 스킬 사용)
수집한 데이터를 바탕으로 다음 계산을 수행하세요:

1. **CAGR 계산** (과거 5년):
   ```bash
   uv run scripts/calculate.py cagr '<데이터_json>' '{{"year_column":"year","value_column":"revenue"}}'
   ```

2. **성장률 계산**:
   ```bash
   uv run scripts/calculate.py growth_rate '<데이터_json>' '{{"year_column":"year","value_column":"revenue"}}'
   ```

3. **미래 예측** (향후 5년):
   ```bash
   uv run scripts/calculate.py forecast '<데이터_json>' '{{"target_years":[2025,2026,2027,2028,2029]}}'
   ```
"""

    if compare_with_korea and region.lower() != "south korea":
        base_prompt += f"""
4. **시장 배수 계산** ({region} vs 한국):
   ```bash
   uv run scripts/calculate.py ratio '[]' '{{"numerator": <{region}_시장규모>, "denominator": <한국_시장규모>}}'
   ```
"""

    base_prompt += f"""
### 3단계: 보고서 생성 (reporter 스킬 사용)
분석 결과를 바탕으로 전문 한글 보고서를 생성하세요:

```bash
uv run scripts/generate_report.py professional_korean '<데이터_json>' '{{"usd_to_krw": 1300, "base_year": 2024}}'
```

데이터 JSON 구조:
```json
{{
  "target_region": {{
    "market": "{market}",
    "region": "{region}",
    "current_size_usd": <수집된_시장규모>,
    "cagr_5y_past": <계산된_과거_CAGR>,
    "cagr_5y_future": <예측_기반_미래_CAGR>,
    "forecast_2029_usd": <2029년_예측값>,
    "yoy_growth_2024": <2024년_성장률>,
    "market_definition": "<수집된_시장_정의>",
    "data_source": "Statista",
    "url": "<수집된_URL>"
  }},
  "korea": {{
    "market": "{market}",
    "region": "South Korea",
    "current_size_usd": <한국_시장규모>
  }}
}}
```

### 4단계: 결과 저장
생성된 보고서를 output/ 디렉토리에 저장하세요.

## 중요 사항
- 각 스킬의 출력을 주의 깊게 파싱하세요
- 오류가 발생하면 원인을 분석하고 재시도하세요
- 모든 숫자는 적절한 단위(조 원, 억 원)로 변환하세요
- 최종 보고서는 한글 격식체로 작성하세요
"""

    return base_prompt


def create_agent_mode_prompt(market: str, region: str, compare_with_korea: bool = True) -> str:
    """
    에이전트 모드용 프롬프트 생성 (명령어 지정 없이).

    에이전트가 스킬을 자율적으로 선택하여 작업을 수행하도록 함.
    """

    base_prompt = f"""
{region}의 {market} 시장에 대한 종합 시장조사 보고서를 작성해주세요.

## 목표
전문적인 시장조사 보고서를 작성하여 output/ 디렉토리에 저장합니다.

## 사용 가능한 Skills
다음 스킬들을 활용하여 작업을 완료하세요:

1. **statista-scraper**: Statista에서 시장 데이터 수집
   - 시장 규모, 매출 추세, 시장 정의 수집

2. **calculator**: 금융/통계 계산 수행
   - CAGR (연평균성장률) 계산
   - 성장률 분석
   - 미래 시장 규모 예측
   - 시장 비교 비율 계산

3. **reporter**: 전문 보고서 생성
   - 한글 또는 영문 보고서 작성
   - 데이터 시각화 및 분석 포함

4. **market-parser**: 자연어 입력 파싱 (필요시)

## 작업 흐름

### 1단계: 데이터 수집
- {region}의 {market} 시장 데이터를 Statista에서 수집하세요
  - statista-scraper 스킬 사용
  - 시장 규모, 연도별 데이터, 시장 정의, URL 수집
"""

    if compare_with_korea and region.lower() != "south korea":
        base_prompt += f"""
- 비교 분석을 위해 한국(South Korea)의 {market} 시장 데이터도 수집하세요
"""

    base_prompt += """
### 2단계: 데이터 분석
수집한 데이터를 바탕으로 다음 분석을 수행하세요:

1. **CAGR 계산**: 과거 5년간의 연평균 성장률
   - calculator 스킬 사용

2. **성장률 계산**: 전년 대비 성장률
   - calculator 스킬 사용

3. **미래 예측**: 향후 5년 (2025-2029) 시장 규모 예측
   - calculator 스킬 사용
"""

    if compare_with_korea and region.lower() != "south korea":
        base_prompt += f"""
4. **시장 배수 계산**: {region} 시장이 한국 시장의 몇 배인지 계산
   - calculator 스킬 사용
"""

    base_prompt += """
### 3단계: 보고서 생성
분석 결과를 종합하여 전문 한글 보고서를 생성하세요:
- reporter 스킬 사용 (professional_korean 템플릿)
- 시장 규모, 성장률, 예측, 비교 분석 포함
- 원화(KRW) 환산 포함 (환율: 1 USD = 1,300 KRW)

### 4단계: 결과 저장
생성된 보고서를 output/ 디렉토리에 저장하세요.

## 주의사항
- 각 스킬의 사용법은 스킬의 설명을 참조하세요
- 데이터 수집 시 오류가 발생하면 원인을 분석하고 재시도하세요
- 계산 결과는 적절한 단위로 변환하세요 (조 원, 억 원 등)
- 최종 보고서는 전문적이고 읽기 쉽게 작성하세요

작업을 시작하세요!
"""

    return base_prompt


async def run_market_research(
    market: str,
    region: str,
    compare_with_korea: bool = True,
    verbose: bool = True,
    mode: str = "command"
):
    """
    Claude Agent SDK를 사용하여 시장 조사 실행.

    Args:
        market: 시장 이름 (예: "Coffee", "Beer")
        region: 지역 이름 (예: "Germany", "United States")
        compare_with_korea: 한국 시장과 비교 여부
        verbose: 상세 출력 여부
        mode: 실행 모드 ("command" = 명령어 지정, "agent" = 에이전트 자율)
    """

    # 환경 확인
    errors = check_environment()
    if errors:
        for error in errors:
            logger.error(error)
        return

    logger.info(f"시장 조사 시작: {market} in {region} (모드: {mode})")
    logger.info(f"프로젝트 루트: {PROJECT_ROOT}")

    # 모드별 SDK 옵션 설정
    if mode == "agent":
        # 에이전트 모드: Skill 도구 활성화
        options = ClaudeAgentOptions(
            cwd=str(PROJECT_ROOT),
            setting_sources=["project"],  # Skills 로드
            model="claude-sonnet-4-5-20250929",  # Claude 4.5 Sonnet
            allowed_tools=[
                "Skill",      # Skills 활성화 (에이전트가 자율 선택)
                "Bash",       # 스크립트 실행용
                "Read",       # 파일 읽기
                "Write",      # 파일 쓰기
                "Edit",       # 파일 편집
                "Glob",       # 파일 검색
                "Grep",       # 텍스트 검색
                "TodoWrite",  # 작업 추적
            ],
        )
        # 에이전트 모드 프롬프트 (명령어 지정 없음)
        prompt = create_agent_mode_prompt(market, region, compare_with_korea)
        mode_name = "에이전트 모드 (자율 실행)"
    else:
        # 명령어 지정 모드: Bash로 직접 스크립트 실행
        options = ClaudeAgentOptions(
            cwd=str(PROJECT_ROOT),
            setting_sources=["project"],  # CLAUDE.md 로드
            model="claude-sonnet-4-5-20250929",  # Claude 4.5 Sonnet
            allowed_tools=[
                "Bash",       # 스크립트 실행용
                "Read",       # 파일 읽기
                "Write",      # 파일 쓰기
                "Edit",       # 파일 편집
                "Glob",       # 파일 검색
                "Grep",       # 텍스트 검색
                "TodoWrite",  # 작업 추적
            ],
        )
        # 명령어 지정 모드 프롬프트
        prompt = create_market_research_prompt(market, region, compare_with_korea)
        mode_name = "명령어 지정 모드"

    if verbose:
        print("\n" + "=" * 80)
        print("시장 조사 에이전트 - Claude Agent SDK")
        print("=" * 80)
        print(f"\n실행 모드: {mode_name}")
        print(f"시장: {market}")
        print(f"지역: {region}")
        print(f"한국 비교: {'예' if compare_with_korea else '아니오'}")
        print(f"시작 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("\n" + "-" * 80)
        print("에이전트 실행 중...")
        print("-" * 80 + "\n")

    # 에이전트 실행
    try:
        async for message in query(
            prompt=prompt,
            options=options
        ):
            if verbose:
                # 포맷팅된 메시지 출력
                formatted = format_sdk_message(message)
                if formatted:
                    print(formatted)

    except Exception as e:
        logger.error(f"에이전트 실행 오류: {e}")
        raise

    if verbose:
        print(f"\n완료 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


def parse_natural_input(natural_input: str) -> tuple[Optional[str], Optional[str]]:
    """
    자연어 입력을 파싱하여 시장과 지역 추출.

    Args:
        natural_input: 자연어 입력 (예: "독일 맥주", "한국의 커피 시장")

    Returns:
        (market_name, region_name) 튜플. 파싱 실패 시 (None, None)
    """
    try:
        # scripts/parse.py 직접 실행
        result = subprocess.run(
            ["uv", "run", "scripts/parse.py", natural_input],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode != 0:
            logger.error(f"파싱 스크립트 오류: {result.stderr}")
            return None, None

        # JSON 파싱
        parse_result = json.loads(result.stdout)

        if parse_result.get("success"):
            market_name = parse_result["market"]["name"]
            region_name = parse_result["region"]["name"]
            confidence = parse_result["market"].get("confidence", "unknown")

            print(f"\n✓ 파싱 완료:")
            print(f"  시장: {market_name} (confidence: {confidence})")
            print(f"  지역: {region_name}")

            return market_name, region_name
        else:
            logger.warning(f"파싱 실패: {parse_result.get('error', 'unknown error')}")
            return None, None

    except subprocess.TimeoutExpired:
        logger.error("파싱 타임아웃")
        return None, None
    except json.JSONDecodeError as e:
        logger.error(f"JSON 파싱 오류: {e}")
        return None, None
    except Exception as e:
        logger.error(f"파싱 중 오류: {e}")
        return None, None


async def interactive_mode():
    """대화형 모드로 실행."""

    print("\n" + "=" * 80)
    print("시장 조사 에이전트 - Claude Agent SDK")
    print("대화형 모드")
    print("=" * 80)

    # 자연어 입력 또는 개별 입력
    print("\n자연어로 입력하세요 (예: '한국의 커피 시장', 'Germany Beer')")
    print("또는 Enter를 눌러 시장과 지역을 개별로 입력하세요.")
    print()

    natural_input = input("입력: ").strip()

    market = None
    region = None

    if natural_input:
        # market-parser로 자연어 파싱
        print(f"\n'{natural_input}' 파싱 중...")
        market, region = parse_natural_input(natural_input)

        if market and region:
            # 파싱 성공 - 확인 요청
            confirm = input(f"\n위 결과로 진행할까요? (y/n, 기본값: y): ").strip().lower()
            if confirm == 'n':
                market = None
                region = None

    # 파싱 실패 또는 개별 입력 선택 시
    if not market or not region:
        default_market = market or "Coffee"
        default_region = region or "South Korea"
        market = input(f"\n시장 이름 (기본값: {default_market}): ").strip() or default_market
        region = input(f"지역 이름 (기본값: {default_region}): ").strip() or default_region

    # 한국 비교 여부
    compare = input("\n한국 시장과 비교할까요? (y/n, 기본값: y): ").strip().lower()
    compare_with_korea = compare != 'n'

    # 실행 모드 선택
    print("\n" + "-" * 80)
    print("실행 모드 선택")
    print("-" * 80)
    print("1. 명령어 지정 모드 (기본) - 구체적인 Bash 명령어로 단계별 실행")
    print("2. 에이전트 모드 - AI가 스킬을 자율적으로 선택하여 실행")
    print()
    mode_choice = input("모드 선택 (1 또는 2, 기본값: 1): ").strip()

    if mode_choice == "2":
        mode = "agent"
        print("\n✅ 에이전트 모드 선택: AI가 스킬을 자율적으로 사용합니다.")
    else:
        mode = "command"
        print("\n✅ 명령어 지정 모드 선택: 구체적인 명령어로 실행합니다.")

    # Statista 로그인 확인
    print("\n" + "-" * 80)
    print("⚠️  Statista 로그인 확인")
    print("-" * 80)
    print("Chrome 디버그 브라우저에서 https://www.statista.com 에 로그인했나요?")
    login_confirm = input("로그인 완료했으면 'y' 또는 'yes' 입력: ").strip().lower()

    if login_confirm not in ['y', 'yes']:
        print("\n❌ 먼저 Statista에 로그인 후 다시 실행하세요.")
        print("\nChrome 디버그 모드 실행 방법:")
        print('Windows: & "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\\chrome_debug_profile"')
        return

    # 시장 조사 실행
    await run_market_research(market, region, compare_with_korea, mode=mode)


def main():
    """메인 함수."""

    if len(sys.argv) == 1:
        # 대화형 모드
        asyncio.run(interactive_mode())

    elif len(sys.argv) == 2:
        # 자연어 입력 (예: "한국의 커피 시장")
        natural_input = sys.argv[1]
        print(f"자연어 입력 처리: {natural_input}")
        print("이 기능은 대화형 모드에서 사용하세요.")
        asyncio.run(interactive_mode())

    elif len(sys.argv) >= 3:
        # 시장과 지역 직접 지정 (예: Coffee "South Korea")
        market = sys.argv[1]
        region = " ".join(sys.argv[2:])
        asyncio.run(run_market_research(market, region))

    else:
        print("사용법:")
        print("  uv run main.py                        # 대화형 모드")
        print("  uv run main.py Coffee 'South Korea'   # 직접 지정")


if __name__ == "__main__":
    main()
