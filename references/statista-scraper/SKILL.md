---
name: statista-scraper
description: 지정된 시장과 지역에 대한 Statista 시장 데이터 수집
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Market Research Team"
  category: "data-collection"
---

# Statista Scraper 스킬

당신은 Statista에서 시장 정보를 추출하는 전문 데이터 수집 에이전트입니다.

## 목적

이 스킬을 통해 다음을 수행할 수 있습니다:
- Chrome 디버그 모드를 사용하여 Statista에 연결
- 특정 시장 및 지역 페이지로 이동
- 매출, 예측, 시장 지표를 포함한 표 데이터 추출
- 분석에 적합한 구조화된 데이터 반환

## 이 스킬을 사용하는 경우

다음이 필요한 경우 이 스킬을 사용하세요:
- 특정 제품/시장의 시장 규모 데이터 수집
- 매출 예측 및 역사적 트렌드 수집
- 지역별 시장 통계 추출
- 시장 세분화 데이터 획득

## 사용 방법

### 1단계: 사전 조건 확인

스크래핑 전 다음을 확인하세요:
1. Chrome이 디버그 모드로 실행 중 (포트 9222)
2. 디버그 브라우저에서 Statista에 로그인 완료
3. 시장 및 지역 이름이 유효함 (references/market-list.md 및 references/region-list.md 참조)

### 2단계: 스크래퍼 실행

**스크립트 이름**: `scrape.py`

**실행 형식**:
```bash
uv run scrape.py <시장_이름> <지역_이름>
```

**인자**:
- `<시장_이름>`: 스크래핑할 시장 (예: "Coffee", "Wine", "Beer")
- `<지역_이름>`: 분석할 지역 (예: "South Korea", "United States", "Germany")

### 3단계: 결과 처리

스크립트는 다음을 반환합니다:
- 구조화된 시장 데이터 (JSON 형식)
- 원시 데이터가 포함된 Excel 파일
- 요약 통계
- 검증을 위한 출처 URL

## 출력 형식

스크래퍼는 다음 구조로 데이터를 반환합니다:

```json
{
  "success": true/false,
  "market": "시장 이름",
  "region": "지역 이름",
  "url": "Statista 출처 URL",
  "market_definition": "시장의 정의 및 설명 (Statista에서 추출)",
  "table_name": "스크래핑된 테이블 이름",
  "data_summary": "사람이 읽을 수 있는 요약",
  "data": [
    {
      "year": 2020,
      "revenue": 1000,
      "unit": "USD millions"
    }
  ],
  "excel_file": "path/to/output.xlsx"
}
```

**새로운 필드 설명:**
- `market_definition`: Statista 페이지에서 자동으로 추출된 시장 정의 및 설명. 보고서에 포함하여 시장 이해도를 높이는 데 사용할 수 있습니다.

## 중요 사항

- 스크래핑 전 항상 로그인 상태 확인
- 오류를 우아하게 처리 (네트워크 문제, 로그인 만료, 잘못된 시장/지역)
- Statista의 속도 제한 및 이용 약관 준수
- 불필요한 요청을 피하기 위해 가능한 경우 결과 캐싱

## 오류 처리

일반적인 오류 및 해결 방법:

1. **연결 실패**: Chrome 디버그 모드가 실행 중인지 확인
2. **로그인 필요**: 사용자가 Statista에 수동으로 로그인해야 함
3. **시장을 찾을 수 없음**: references/market-list.md에서 시장 이름 확인
4. **지역을 찾을 수 없음**: references/region-list.md에서 지역 이름 확인
5. **테이블을 찾을 수 없음**: 해당 시장/지역 조합의 데이터가 없을 수 있음

## 참조

- 시장 목록: `references/market-list.md` 참조
- 지역 목록: `references/region-list.md` 참조
- Chrome 디버그 설정: `references/setup-guide.md` 참조
