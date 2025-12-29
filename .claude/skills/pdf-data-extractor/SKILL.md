# pdf-data-extractor

PDF 신청서에서 '2. 조사의뢰 정보' 섹션을 파싱하여 필수 데이터(조사국가, 보고서 유형, 품목, 제품 상세정보, 첨부 문서)를 추출하는 스킬

## 사용 시나리오

이 스킬은 다음과 같은 상황에서 사용됩니다:
- PDF 형식의 신청서에서 데이터를 추출해야 할 때
- '2. 조사의뢰 정보' 섹션의 구조화된 정보가 필요할 때
- 조사국가, 보고서 유형, 품목, 제품 상세정보, 첨부 문서 정보를 JSON 형태로 얻고자 할 때

## 사용 방법

### 스크립트 실행

```bash
python .claude/skills/pdf-data-extractor/extract_application_data.py --pdf_path <PDF_파일_경로>
```

### 입력 파라미터

| 파라미터 | 설명 | 필수 |
|---------|------|-----|
| `--pdf_path` | 추출할 PDF 파일의 경로 | ✅ |

### 출력 형식

JSON 형식으로 다음 데이터를 반환합니다:

```json
{
  "country": "조사 대상 국가",
  "report_type": "보고서 유형",
  "product": "품목명",
  "product_details": {
    "description": "제품 설명",
    "specifications": "제품 사양",
    "additional_info": "추가 정보"
  },
  "attachments": [
    "첨부문서1.pdf",
    "첨부문서2.xlsx"
  ]
}
```

## 의존성

이 스킬을 사용하기 전에 다음 패키지가 설치되어 있어야 합니다:

```bash
pip install pdfplumber PyPDF2
```

## 스크립트 목록

| 파일명 | 설명 |
|-------|------|
| `extract_application_data.py` | PDF에서 구조화된 데이터를 추출하는 메인 스크립트 |

## 예제

```bash
# 기본 사용법
python .claude/skills/pdf-data-extractor/extract_application_data.py --pdf_path ./documents/application.pdf

# 출력 예시
# {"country": "미국", "report_type": "시장조사", "product": "전자제품", "product_details": {...}, "attachments": [...]}
```

## 오류 처리

- PDF 파일이 존재하지 않는 경우: FileNotFoundError 발생
- PDF 형식이 잘못된 경우: 에러 메시지와 함께 빈 결과 반환
- '2. 조사의뢰 정보' 섹션을 찾을 수 없는 경우: 해당 필드가 null로 반환됨
