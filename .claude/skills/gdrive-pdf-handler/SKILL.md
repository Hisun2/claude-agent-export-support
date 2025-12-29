# gdrive-pdf-handler

Google Drive API를 통해 PDF 파일을 다운로드하고 파일 형식을 검증하는 스킬

## 설명

이 스킬은 Google Drive 공유 링크에서 PDF 파일을 다운로드하고, 다운로드된 파일이 유효한 PDF인지 검증합니다.

## 사용 방법

### 기본 사용법

```bash
echo '{"gdrive_link": "https://drive.google.com/file/d/FILE_ID/view", "local_path": "./downloads/document.pdf"}' | python gdrive_handler.py
```

### 입력 형식

JSON 형식으로 stdin을 통해 전달:

```json
{
  "gdrive_link": "https://drive.google.com/file/d/FILE_ID/view?usp=sharing",
  "local_path": "/path/to/save/document.pdf"
}
```

### 출력 형식

```json
{
  "success": true,
  "file_path": "/path/to/save/document.pdf",
  "file_size": 123456,
  "is_valid_pdf": true,
  "error": null
}
```

### 에러 응답 예시

```json
{
  "success": false,
  "file_path": null,
  "file_size": 0,
  "is_valid_pdf": false,
  "error": "Invalid Google Drive link format"
}
```

## 의존성

```
google-api-python-client
google-auth
PyPDF2
```

### 설치

```bash
pip install google-api-python-client google-auth PyPDF2
```

## 파일 구조

```
.claude/skills/gdrive-pdf-handler/
├── SKILL.md              # 이 문서
├── gdrive_handler.py     # 메인 스크립트
└── requirements.txt      # Python 의존성
```

## 지원되는 Google Drive 링크 형식

- `https://drive.google.com/file/d/FILE_ID/view`
- `https://drive.google.com/file/d/FILE_ID/view?usp=sharing`
- `https://drive.google.com/open?id=FILE_ID`

## 참고 사항

- 공개 또는 "링크가 있는 모든 사용자" 권한이 설정된 파일만 다운로드 가능
- 대용량 파일의 경우 Google Drive의 바이러스 스캔 경고를 자동으로 처리
- PDF 검증은 파일 헤더와 PyPDF2를 사용하여 수행
