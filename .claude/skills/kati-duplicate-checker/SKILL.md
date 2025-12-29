---
name: kati-duplicate-checker
description: |
  KATI 웹사이트에서 최근 2개년 내 동일 국가/품목/보고서 유형 중복 발행 여부를 자동으로 검색
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Builder Agent"
  category: "utility"
---

# Kati Duplicate Checker

KATI 웹사이트에서 최근 2개년 내 동일 국가/품목/보고서 유형 중복 발행 여부를 자동으로 검색

## 사용 시점

KATI 웹사이트에서 최근 2개년 내 동일 국가/품목/보고서 유형 중복 발행 여부를 자동으로 검색이 필요할 때 사용합니다.

## 지원 기능

- KATI 웹사이트 크롤링하여 중복 보고서 검색

## 사용법

```bash
uv run scripts/check_duplicate.py [arguments]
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
uv run scripts/check_duplicate.py "example_input"
```

## 오류 처리

스크립트 실행 중 오류가 발생하면 다음 형식으로 반환됩니다:

```json
{
  "success": false,
  "error": "오류 메시지"
}
```
