---
name: report-generator
description: |
  검증 완료된 데이터를 기반으로 최종 처리 결과 리포트를 JSON 및 PDF 형식으로 생성
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Builder Agent"
  category: "reporting"
---

# Report Generator

검증 완료된 데이터를 기반으로 최종 처리 결과 리포트를 JSON 및 PDF 형식으로 생성

## 사용 시점

검증 완료된 데이터를 기반으로 최종 처리 결과 리포트를 JSON 및 PDF 형식으로 생성이 필요할 때 사용합니다.

## 지원 기능

- 처리 결과 리포트 생성 및 Google Drive 업로드

## 사용법

```bash
uv run scripts/generate_report.py [arguments]
```

## 입력 형식

CLI 인수 또는 JSON 문자열

## 출력 형식

```json
{
  "success": true,
  "result": {
    // 결과 데이터
  }
}
```

## 예시

```bash
# 기본 사용
uv run scripts/generate_report.py "example_input"
```

## 오류 처리

스크립트 실행 중 오류가 발생하면 다음 형식으로 반환됩니다:

```json
{
  "success": false,
  "error": "오류 메시지"
}
```
