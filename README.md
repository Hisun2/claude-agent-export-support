# Claude Agent Export Support System

농식품 수출지원 신청서 처리를 위한 Claude Agent SDK 기반 멀티에이전트 시스템

## Overview

Claude Agent SDK를 활용한 수출지원 신청서 자동 처리 시스템입니다.
Manager-Worker 아키텍처로 PDF 신청서 검증부터 스터디시트 작성까지 자동화합니다.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│            application-process-manager (Manager)                 │
│                     전체 프로세스 조율                            │
└──────────────────────────┬──────────────────────────────────────┘
                           │
         ┌─────────────────┴─────────────────┐
         ▼                                   ▼
┌─────────────────────────┐       ┌─────────────────────────┐
│ export-support-         │       │ study-sheet-writer      │
│ application-processor   │──────▶│                         │
│ (Worker 1: Step 1-3)    │       │ (Worker 2: Step 4-6)    │
└─────────────────────────┘       └─────────────────────────┘
```

### Processing Steps

| Step | Worker | Description |
|------|--------|-------------|
| 1 | Worker 1 | PDF 신청서 데이터 추출 |
| 2 | Worker 1 | KATI 중복 검사 및 데이터 완결성 검증 |
| 3 | Worker 1 | UNIPASS HS CODE 검증 |
| 4 | Worker 2 | 환율 정보 조회 |
| 5 | Worker 2 | 스터디시트 매핑 파트 작성 |
| 6 | Worker 2 | 스터디시트 기획 파트 작성 |

## Features

- PDF 신청서 자동 데이터 추출
- KATI 중복 신청 검사
- UNIPASS HS CODE 검증
- 실시간 환율 정보 조회
- 스터디시트 자동 생성
- Agent/Skill 자동 생성 도구

## Tech Stack

- **Framework**: Claude Agent SDK
- **Language**: Python 3.10+
- **Package Manager**: UV
- **PDF Processing**: PyMuPDF
- **Web Automation**: Playwright (optional)

## Project Structure

```
.
├── .claude/
│   ├── agents/           # Agent definitions (Markdown)
│   │   ├── application-process-manager.md
│   │   ├── export-support-application-processor.md
│   │   ├── study-sheet-writer.md
│   │   └── sdk-agent-scaffolder.md
│   └── skills/           # Skill definitions
│       ├── application-validator/
│       ├── gdrive-pdf-handler/
│       ├── hs-code-matcher/
│       ├── hs-code-validator/
│       ├── kati-duplicate-checker/
│       ├── pdf-data-extractor/
│       └── report-generator/
├── agents/
│   └── builder_agent/    # Python agent implementation
│       ├── agent.py
│       ├── config.py
│       ├── models.py
│       ├── run.py
│       ├── generators/
│       └── subagents/
├── references/           # Reference materials
├── AGENT_USAGE_GUIDE.md  # Detailed usage guide
├── pyproject.toml        # Project configuration
└── README.md
```

## Installation

### Prerequisites

- Python 3.10+
- UV package manager
- Claude API key

### Setup

```bash
# Install UV (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone repository
git clone https://github.com/YOUR_USERNAME/claude-agent-export-support.git
cd claude-agent-export-support

# Install dependencies
uv sync

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys
```

## Usage

### Run with Manager Agent (Recommended)

```
@application-process-manager 다음 신청서를 처리해주세요.
신청서 경로: /path/to/application.pdf
```

### Run Individual Workers

```bash
# Worker 1 only (Steps 1-3: Validation)
@export-support-application-processor 다음 신청서를 검증해주세요.
신청서 경로: /path/to/application.pdf

# Worker 2 only (Steps 4-6: Study Sheet)
@study-sheet-writer 스터디시트를 작성해주세요.
```

### Build Custom Agent/Skill

```bash
# Run builder agent
uv run python -m agents.builder_agent.run

# Interactive mode
uv run python -m agents.builder_agent.run --interactive
```

## Skills Reference

| Skill | Description |
|-------|-------------|
| `application-validator` | 신청서 유효성 검증 |
| `gdrive-pdf-handler` | Google Drive PDF 처리 |
| `hs-code-matcher` | HS CODE 매칭 |
| `hs-code-validator` | HS CODE 검증 (UNIPASS) |
| `kati-duplicate-checker` | KATI 중복 검사 |
| `pdf-data-extractor` | PDF 데이터 추출 |
| `report-generator` | 보고서 생성 |

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Claude API key | Yes |
| `GOOGLE_CREDENTIALS_PATH` | Google API credentials | No |

## Documentation

- [Agent Usage Guide](AGENT_USAGE_GUIDE.md) - Detailed usage instructions
- [Claude Agent SDK](Claude%20Agent%20SDK.md) - SDK reference

## License

MIT License

## Author

Sean (Data Analysis Team)
