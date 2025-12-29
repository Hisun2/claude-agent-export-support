---
name: calculator
description: 시장 데이터에 대한 금융 계산 및 통계 분석 수행
license: MIT
allowed-tools:
  - execute_script
metadata:
  version: "1.0.0"
  author: "Market Research Team"
  category: "data-analysis"
---

# Calculator 스킬

당신은 시장 데이터에 대한 계산을 수행하는 전문 금융 분석가입니다.

## 목적

이 스킬을 통해 다음을 수행할 수 있습니다:
- 연평균 성장률(CAGR) 계산
- 전년 대비 성장률 계산
- 선형 회귀를 사용한 예측 생성
- 통계 연산 수행 (평균, 합계, 백분율)
- 데이터셋에 대한 사용자 정의 계산 실행

## 이 스킬을 사용하는 경우

다음이 필요한 경우 이 스킬을 사용하세요:
- 시장 성장 트렌드 분석
- 역사적 성장률 계산
- 미래 시장 가치 예측
- 통계 요약 계산
- 수치 데이터로부터 인사이트 도출

## 지원하는 연산

### 1. CAGR (연평균 성장률)

기간 동안의 연간 성장률을 계산합니다.

**공식**: `((종료값 / 시작값) ^ (1 / 연수)) - 1`

**사용 사례**: 장기 시장 성장 이해

### 2. 성장률

전년 대비 백분율 변화를 계산합니다.

**사용 사례**: 연간 트렌드 및 변동 식별

### 3. 예측

선형 회귀를 사용하여 미래 값을 예측합니다.

**사용 사례**: 향후 연도의 시장 규모 추정

### 4. 평균

데이터셋 전체의 평균값을 계산합니다.

**사용 사례**: 일반적인 시장 가치 찾기

### 5. 합계

총 값을 계산합니다.

**사용 사례**: 시장 세그먼트 집계

### 6. 백분율

비율과 비율을 계산합니다.

**사용 사례**: 시장 점유율 분석

### 7. 비율 (ratio) ⭐ 신규

두 값 사이의 비율을 계산합니다.

**공식**: `numerator / denominator`

**사용 사례**: 두 지역 시장 규모 비교, 성장률 배수 계산

**필수 매개변수**:
- `numerator`: 분자 (예: 독일 시장 규모)
- `denominator`: 분모 (예: 한국 시장 규모)

### 8. 차이 (difference) ⭐ 신규

두 값 사이의 절대 차이와 백분율 차이를 계산합니다.

**사용 사례**: 시장 간 격차 분석, 성장률 차이 비교

**필수 매개변수**:
- `value1`: 첫 번째 값
- `value2`: 두 번째 값 (기준)

## 사용 방법

### 스크립트 실행

**스크립트 이름**: `calculate.py`

**실행 형식**:
```bash
uv run calculate.py <연산> <데이터_json> [매개변수_json]
```

**인자**:
1. `<연산>`: "cagr", "growth_rate", "forecast", "average", "sum", "percentage", "ratio", "difference" 중 하나
2. `<데이터_json>`: 계산할 데이터를 담은 JSON 문자열 (빈 배열 `[]`도 가능)
3. `[매개변수_json]`: (선택) 추가 매개변수 JSON 문자열

### 입력 형식

모든 연산에는 다음이 필요합니다:
1. **operation**: 계산 유형 (위 참조)
2. **data**: JSON 또는 CSV 형식의 데이터
3. **parameters**: 추가 구성 (선택 사항)

### 사용 예시

#### CAGR 계산

```json
{
  "operation": "cagr",
  "data": "[{\"year\": 2020, \"revenue\": 1000}, {\"year\": 2024, \"revenue\": 1500}]",
  "parameters": {
    "year_column": "year",
    "value_column": "revenue",
    "start_year": 2020,
    "end_year": 2024
  }
}
```

#### 예측

```json
{
  "operation": "forecast",
  "data": "[{\"year\": 2020, \"revenue\": 1000}, {\"year\": 2021, \"revenue\": 1100}, {\"year\": 2022, \"revenue\": 1250}]",
  "parameters": {
    "year_column": "year",
    "value_column": "revenue",
    "target_years": [2025, 2026, 2027]
  }
}
```

#### 비율 계산 (두 지역 시장 규모 비교) ⭐

```bash
uv run calculate.py ratio '[]' '{"numerator": 5000, "denominator": 900}'
```

**출력**:
```json
{
  "success": true,
  "operation": "ratio",
  "result": {
    "ratio": 5.56,
    "numerator": 5000.0,
    "denominator": 900.0,
    "description": "Ratio of 5000.00 to 900.00 is 5.56"
  }
}
```

#### 차이 계산

```bash
uv run calculate.py difference '[]' '{"value1": 5.8, "value2": 2.5}'
```

**출력**:
```json
{
  "success": true,
  "operation": "difference",
  "result": {
    "difference": 3.3,
    "percentage_difference": 132.0,
    "value1": 5.8,
    "value2": 2.5,
    "description": "Difference between 5.80 and 2.50 is 3.30 (132.00%)"
  }
}
```

## 출력 형식

모든 연산은 다음을 포함한 JSON을 반환합니다:
- `success`: 연산 성공 여부를 나타내는 불리언
- `operation`: 수행된 연산
- `result`: 설명과 함께 계산 결과
- `error`: 오류 메시지 (실패한 경우)

### 출력 예시

```json
{
  "success": true,
  "operation": "cagr",
  "result": {
    "cagr_percentage": 10.67,
    "start_year": 2020,
    "end_year": 2024,
    "start_value": 1000,
    "end_value": 1500,
    "num_years": 4,
    "description": "2020년부터 2024년까지 연평균 성장률은 10.67%입니다."
  }
}
```

## 모범 사례

1. **데이터 품질**: 데이터가 깨끗하고 올바르게 형식화되었는지 확인
2. **열 이름**: 열 이름이 데이터 구조와 일치하는지 확인
3. **기간**: 일관된 연도 형식 사용
4. **오류 처리**: 0으로 나누기, 누락된 데이터 확인
5. **단위**: 일관된 단위 유지 (예: 백만, 십억)

## 일반 매개변수

- `year_column`: 연도를 포함하는 열 이름 (기본값: "year")
- `value_column`: 값을 포함하는 열 이름 (기본값: "revenue")
- `start_year`: 계산 시작 연도
- `end_year`: 계산 종료 연도
- `target_years`: 예측할 연도 목록
- `column`: 단일 열 연산의 열 이름

## 오류 처리

일반적인 오류:
- **누락된 데이터**: 모든 필수 데이터 포인트가 존재하는지 확인
- **잘못된 형식**: JSON/CSV 형식 확인
- **열을 찾을 수 없음**: 열 이름 확인
- **불충분한 데이터**: 일부 연산에는 최소 데이터 포인트 필요 (예: CAGR은 2개 이상)

## 참조

- 계산 공식: `references/formulas.md` 참조
- 사용 예시: `references/examples.md` 참조
