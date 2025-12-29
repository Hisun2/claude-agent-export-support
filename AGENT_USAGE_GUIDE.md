# 수출 지원 신청서 처리 에이전트 시스템 사용 가이드

## 시스템 개요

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
│ (Worker 1: 1-3단계)     │ 결과   │ (Worker 2: 4-6단계)     │
└─────────────────────────┘ 전달   └─────────────────────────┘
```

### 에이전트 파일 위치
```
.claude/agents/
├── application-process-manager.md    # Manager (전체 조율)
├── export-support-application-processor.md  # Worker 1 (1-3단계)
└── study-sheet-writer.md             # Worker 2 (4-6단계)
```

---

## 실행 방법

### 방법 1: Manager Agent로 전체 프로세스 실행 (권장)

Claude Code에서 다음과 같이 입력:

```
@application-process-manager 다음 신청서를 처리해주세요.

신청서 경로: C:\Users\swhs9\Sean\농맞춤 실무\(202511-36) (주)낙천 멕시코 막걸리\25년+수출기업맞춤형+조사+사업신청서(fin)_낙천.pdf
```

또는 Task 도구 사용:

```
Task: application-process-manager
Prompt: 다음 신청서를 처리해주세요.
신청서 경로: [PDF 파일 경로]
```

### 방법 2: Worker 개별 실행

#### Worker 1만 실행 (1-3단계: 신청서 검증)
```
@export-support-application-processor 다음 신청서를 검증해주세요.

신청서 경로: [PDF 파일 경로]
```

#### Worker 2만 실행 (4-6단계: 스터디시트 작성)
```
@study-sheet-writer Worker 1 결과를 바탕으로 스터디시트를 작성해주세요.

입력 데이터:
{
  "application_data": {
    "company_name": "주식회사 낙천",
    "product_name": "까메오 막걸리",
    "item_category": "막걸리",
    "hs_code": "2206.00.2030",
    "target_country": "멕시코"
  }
}

원본 신청서: [PDF 파일 경로]
```

---

## 단계별 처리 내용

### Worker 1: export-support-application-processor (1-3단계)

| 단계 | 내용 | 출력 |
|------|------|------|
| **1단계** | 신청서 수집 및 데이터 추출 | 업체명, 상품명, 품목, HS CODE, 조사국가 등 |
| **2단계** | 중복 및 완결성 검증 | KATI 중복 여부, 필수 데이터 누락 체크 |
| **3단계** | HS CODE 검증 | UNIPASS API 검증, 국가별 세부코드 |

**중요**: 품목 추출 시 브랜드명 제외
- ❌ "까메오 막걸리" → ✅ "막걸리"
- ❌ "비비고 만두" → ✅ "만두"

### Worker 2: study-sheet-writer (4-6단계)

| 단계 | 내용 | 출력 |
|------|------|------|
| **4단계** | 환율 정보 조회 | USD + 현지 화폐 환율 |
| **5단계** | 스터디시트 매핑 파트 | 기본정보, 유통구조, 제품상세 17개 항목, 체크리스트 점수 |
| **6단계** | 스터디시트 기획 파트 | 진출단계 분석, 시장규모 방향, 인터뷰 기획 |

---

## 출력 형식

### 성공 시 출력 예시
```json
{
  "success": true,
  "result": {
    "worker1_summary": {
      "company": "주식회사 낙천",
      "product": "까메오 막걸리",
      "item_category": "막걸리",
      "country": "멕시코",
      "hs_code": "2206.00.2030",
      "validation_passed": true
    },
    "worker2_summary": {
      "exchange_rate": "1 USD = 1,450 원 | 1 MXN = 74.49 원",
      "mapping_completed": true,
      "planning_completed": true
    }
  },
  "summary": "전체 처리 완료"
}
```

---

## 환율 조회 참고

### 국가-화폐 매핑
| 국가 | 화폐 코드 | 표기 방식 |
|------|----------|----------|
| 미국 | USD | 1 USD = XXXX 원 |
| 일본 | JPY | 100 JPY = XXXX 원 |
| 베트남 | VND | 100 VND = XXXX 원 |
| 인도네시아 | IDR | 100 IDR = XXXX 원 |
| 멕시코 | MXN | 1 MXN = XXXX 원 |
| 중국 | CNY | 1 CNY = XXXX 원 |
| 독일/프랑스/스페인 | EUR | 1 EUR = XXXX 원 |
| 싱가포르 | SGD | 1 SGD = XXXX 원 |
| 대만 | TWD | 1 TWD = XXXX 원 |
| UAE | AED | 1 AED = XXXX 원 |
| 가나 | - | 해당 화폐 없음 |

---

## 체크리스트 점수 산정

### 점수 변환 규칙
| 체크 표시 | 점수 |
|----------|------|
| ○ | 2점 |
| △ | 1점 |
| X | 0점 |

### 16개 항목 (1-1 ~ 4-4)
- **1-1 ~ 1-4**: 시장선점 여부
- **2-1 ~ 2-4**: 가격경쟁력 기반 경쟁
- **3-1 ~ 3-4**: 제품 차별화 가능성
- **4-1 ~ 4-4**: 브랜드 정착 및 고도화

---

## 진출 단계 판단 기준

| 단계 | 명칭 | 특징 |
|------|------|------|
| 1단계 | 시장진입단계 | 제품이 현지 시장에 희소/생소, 수요 가능성 점검 필요 |
| 2단계 | 가격경쟁력단계 | 유사 제품 존재하나 카테고리 미활성화, 가격 경쟁력 검토 |
| 3단계 | 제품 차별화 | 다수 제품 유통 중, 기능/성분/콘셉트 차별화 필요 |
| 4단계 | 브랜드 정착 | 장기 확장 전략, 포지셔닝/마케팅/현지화 중요 |

---

## 자주 사용하는 명령어

### 전체 프로세스 실행
```
@application-process-manager [PDF 경로]로 신청서 전체 프로세스 실행
```

### 특정 단계만 재실행
```
@study-sheet-writer 환율 조회(4단계)만 다시 실행해주세요.
국가: 멕시코
```

### 기획 파트만 수정
```
@study-sheet-writer 기획 파트(6단계) 인터뷰 질문을 수정해주세요.
인터뷰 대상: 수입 유통업체, 통관 전문가
```

---

## 참고 자료

### 내부 시스템
- 내부현황표: https://docs.google.com/spreadsheets/d/1Z17KMGvo1Ic5JxJmuiU2CuhdAmHft_OWfL36oclVqGU/edit?gid=342310151#gid=342310151
- 스터디시트 템플릿: (스터디시트) 2025 농맞춤_시장

### 외부 시스템
- KATI: https://www.kati.net/
- aT수출종합지원: https://global.at.or.kr/
- 관세청 UNIPASS: https://unipass.customs.go.kr/clip
- 하나은행 환율: https://www.kebhana.com/cms/rate/

### 참고 코드
- 환율 조회: `농맞춤 실무/스터디 자동화/StudySheet_Inserter_v0.3.py`
  - `get_exchange_rate_formatted()` 함수
  - `COUNTRY_CURRENCY_MAPPING` 딕셔너리
  - `parse_checklist_scores()` 함수

---

## 문제 해결

### Worker 1 실패 시
1. PDF 파일 경로 확인
2. PDF 파일 손상 여부 확인
3. 필수 필드 누락 시 수동 입력 후 재시도

### Worker 2 실패 시
1. Worker 1 결과가 정상인지 확인
2. 환율 조회 실패 시 수동 입력
3. Google Sheets 접근 권한 확인

### 환율 조회 실패 시
```
# 수동 환율 입력 예시
환율: 1 USD = 1,450 원 | 1 MXN = 74.49 원 (2025-12-01 기준)
```

---

## 버전 정보

- **시스템 버전**: 1.0.0
- **생성일**: 2025-12-19
- **에이전트 구조**: Manager + 2 Workers
