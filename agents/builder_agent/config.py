"""
Builder Agent - 설정 모듈
"""

from dataclasses import dataclass, field
from typing import List, Optional
from pathlib import Path


@dataclass
class BuilderConfig:
    """Builder Agent 설정"""

    # 기본 정보
    name: str = "builder-agent"
    display_name: str = "Worker Builder Agent"

    # 경로 설정
    project_root: Path = field(default_factory=lambda: Path.cwd())
    agents_output_dir: str = ".claude/agents"
    skills_output_dir: str = ".claude/skills"

    # 모델 설정
    advisor_model: str = "claude-sonnet-4-5-20250929"
    planner_model: str = "claude-sonnet-4-5-20250929"
    builder_model: str = "claude-opus-4-5-20251101"  # Opus for complex generation

    # 재시도 설정
    max_retries: int = 3
    retry_delay: float = 1.0
    timeout: int = 300

    # 도구 설정
    allowed_tools: List[str] = field(default_factory=lambda: [
        "Read", "Write", "Edit", "Bash", "Glob", "Grep", "Skill"
    ])

    # MCP 서버
    mcp_servers: List[str] = field(default_factory=list)

    def __post_init__(self):
        """초기화 후 처리"""
        if isinstance(self.project_root, str):
            self.project_root = Path(self.project_root)

    @property
    def agents_path(self) -> Path:
        """에이전트 출력 경로"""
        return self.project_root / self.agents_output_dir

    @property
    def skills_path(self) -> Path:
        """스킬 출력 경로"""
        return self.project_root / self.skills_output_dir

    def ensure_directories(self):
        """필요한 디렉토리 생성"""
        self.agents_path.mkdir(parents=True, exist_ok=True)
        self.skills_path.mkdir(parents=True, exist_ok=True)


class ProgressMessages:
    """진행 상태 메시지"""

    # Advisor 단계
    ADVISOR_START = "프로세스 분석 중..."
    ADVISOR_ANALYZING = "프로세스 단계 식별 중..."
    ADVISOR_FINDING_INEFFICIENCIES = "비효율 요소 탐색 중..."
    ADVISOR_SUGGESTING = "개선안 생성 중..."
    ADVISOR_COMPLETE = "프로세스 분석 완료"

    # Planner 단계
    PLANNER_START = "Worker 에이전트 설계 중..."
    PLANNER_DESIGNING = "에이전트 구조 설계 중..."
    PLANNER_IDENTIFYING_SKILLS = "필요 Skills 식별 중..."
    PLANNER_COMPLETE = "에이전트 설계 완료"

    # Worker Builder 단계
    BUILDER_START = "Worker 에이전트 생성 중..."
    BUILDER_CREATING_SKILLS = "Skills 생성 중..."
    BUILDER_CREATING_WORKER = "Worker .md 파일 생성 중..."
    BUILDER_VALIDATING = "출력 검증 중..."
    BUILDER_COMPLETE = "Worker 에이전트 생성 완료"
