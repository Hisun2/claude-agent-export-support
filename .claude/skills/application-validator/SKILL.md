---
name: application-validator
description: |
  신청서의 데이터 완결성을 검증. 제품 개수, 필수 첨부 문서, 필드 누락 여부 등을 체크
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Builder Agent"
  category: "utility"
---

# Application Validator

신청서의 데이터 완결성을 검증. 제품 개수, 필수 첨부 문서, 필드 누락 여부 등을 체크

## 사용 시점

신청서의 데이터 완결성을 검증. 제품 개수, 필수 첨부 문서, 필드 누락 여부 등을 체크이 필요할 때 사용합니다.

## 지원 기능

- 보고서 유형별 필수 요구사항 검증

## 사용법

```bash
uv run scripts/validate_application.py [arguments]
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
uv run scripts/validate_application.py "example_input"
```

## 오류 처리

스크립트 실행 중 오류가 발생하면 다음 형식으로 반환됩니다:

```json
{
  "success": false,
  "error": "오류 메시지"
}
```
