---
name: hs-code-matcher
description: |
  품목 및 제품 특성을 기반으로 적합한 HS CODE를 자동으로 추천. 기존 승인 데이터 학습 기반
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Builder Agent"
  category: "utility"
---

# Hs Code Matcher

품목 및 제품 특성을 기반으로 적합한 HS CODE를 자동으로 추천. 기존 승인 데이터 학습 기반

## 사용 시점

품목 및 제품 특성을 기반으로 적합한 HS CODE를 자동으로 추천. 기존 승인 데이터 학습 기반이 필요할 때 사용합니다.

## 지원 기능

- 품목 키워드 매칭 및 AI 기반 HS CODE 추천
- 기존 승인된 신청서에서 품목-HS CODE 매핑 데이터베이스 구축

## 사용법

```bash
uv run scripts/match_hs_code.py [arguments]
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
uv run scripts/match_hs_code.py "example_input"
```

## 오류 처리

스크립트 실행 중 오류가 발생하면 다음 형식으로 반환됩니다:

```json
{
  "success": false,
  "error": "오류 메시지"
}
```
