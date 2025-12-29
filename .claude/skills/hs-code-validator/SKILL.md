---
name: hs-code-validator
description: |
  관세청 UNIPASS API를 사용하여 HS CODE의 유효성을 검증하고 국가별 세부 코드 조회
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Builder Agent"
  category: "utility"
---

# Hs Code Validator

관세청 UNIPASS API를 사용하여 HS CODE의 유효성을 검증하고 국가별 세부 코드 조회

## 사용 시점

관세청 UNIPASS API를 사용하여 HS CODE의 유효성을 검증하고 국가별 세부 코드 조회이 필요할 때 사용합니다.

## 지원 기능

- UNIPASS API로 HS CODE 검증 및 국가별 세부 정보 조회

## 사용법

```bash
uv run scripts/validate_hs_code.py [arguments]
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
uv run scripts/validate_hs_code.py "example_input"
```

## 오류 처리

스크립트 실행 중 오류가 발생하면 다음 형식으로 반환됩니다:

```json
{
  "success": false,
  "error": "오류 메시지"
}
```
