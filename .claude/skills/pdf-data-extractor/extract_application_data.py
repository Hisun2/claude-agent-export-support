#!/usr/bin/env python3
"""
PDF 신청서에서 '2. 조사의뢰 정보' 섹션을 파싱하여 필수 데이터를 추출하는 스크립트

사용법:
    python extract_application_data.py --pdf_path <PDF_파일_경로>

출력:
    JSON 형식의 추출된 데이터
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Optional


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    PDF 파일에서 텍스트를 추출합니다.
    pdfplumber를 우선 사용하고, 실패 시 PyPDF2를 사용합니다.
    """
    text = ""

    # pdfplumber로 시도
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        if text.strip():
            return text
    except Exception as e:
        print(f"pdfplumber 추출 실패, PyPDF2로 시도합니다: {e}", file=sys.stderr)

    # PyPDF2로 시도
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"PyPDF2 추출 실패: {e}", file=sys.stderr)

    return text


def extract_section(text: str, section_pattern: str, next_section_pattern: Optional[str] = None) -> str:
    """
    텍스트에서 특정 섹션을 추출합니다.
    """
    # 섹션 시작 찾기
    match = re.search(section_pattern, text, re.IGNORECASE | re.MULTILINE)
    if not match:
        return ""

    start_pos = match.end()

    # 다음 섹션까지 또는 문서 끝까지 추출
    if next_section_pattern:
        next_match = re.search(next_section_pattern, text[start_pos:], re.IGNORECASE | re.MULTILINE)
        if next_match:
            return text[start_pos:start_pos + next_match.start()].strip()

    return text[start_pos:].strip()


def parse_investigation_info(text: str) -> dict[str, Any]:
    """
    '2. 조사의뢰 정보' 섹션에서 데이터를 추출합니다.
    """
    result = {
        "country": None,
        "report_type": None,
        "product": None,
        "product_details": {
            "description": None,
            "specifications": None,
            "additional_info": None
        },
        "attachments": []
    }

    # 조사의뢰 정보 섹션 추출
    section_patterns = [
        r"2\.\s*조사의뢰\s*정보",
        r"조사의뢰\s*정보",
        r"II\.\s*조사의뢰",
    ]

    section_text = ""
    for pattern in section_patterns:
        section_text = extract_section(text, pattern, r"3\.\s*|III\.\s*|다음\s*섹션")
        if section_text:
            break

    if not section_text:
        section_text = text  # 섹션을 찾지 못하면 전체 텍스트 사용

    # 조사국가 추출
    country_patterns = [
        r"조사\s*국가\s*[:\s]*([^\n,]+)",
        r"국가\s*[:\s]*([^\n,]+)",
        r"대상\s*국가\s*[:\s]*([^\n,]+)",
    ]
    for pattern in country_patterns:
        match = re.search(pattern, section_text, re.IGNORECASE)
        if match:
            result["country"] = match.group(1).strip()
            break

    # 보고서 유형 추출
    report_patterns = [
        r"보고서\s*유형\s*[:\s]*([^\n,]+)",
        r"조사\s*유형\s*[:\s]*([^\n,]+)",
        r"유형\s*[:\s]*([^\n,]+)",
    ]
    for pattern in report_patterns:
        match = re.search(pattern, section_text, re.IGNORECASE)
        if match:
            result["report_type"] = match.group(1).strip()
            break

    # 품목 추출
    product_patterns = [
        r"품목\s*[:\s]*([^\n,]+)",
        r"제품\s*명?\s*[:\s]*([^\n,]+)",
        r"상품\s*[:\s]*([^\n,]+)",
    ]
    for pattern in product_patterns:
        match = re.search(pattern, section_text, re.IGNORECASE)
        if match:
            result["product"] = match.group(1).strip()
            break

    # 제품 상세정보 추출
    detail_patterns = {
        "description": [r"제품\s*설명\s*[:\s]*([^\n]+)", r"설명\s*[:\s]*([^\n]+)"],
        "specifications": [r"사양\s*[:\s]*([^\n]+)", r"규격\s*[:\s]*([^\n]+)", r"스펙\s*[:\s]*([^\n]+)"],
        "additional_info": [r"추가\s*정보\s*[:\s]*([^\n]+)", r"기타\s*[:\s]*([^\n]+)", r"비고\s*[:\s]*([^\n]+)"],
    }

    for key, patterns in detail_patterns.items():
        for pattern in patterns:
            match = re.search(pattern, section_text, re.IGNORECASE)
            if match:
                result["product_details"][key] = match.group(1).strip()
                break

    # 첨부 문서 추출
    attachment_patterns = [
        r"첨부\s*문서\s*[:\s]*([^\n]+)",
        r"첨부\s*파일\s*[:\s]*([^\n]+)",
        r"첨부\s*자료\s*[:\s]*([^\n]+)",
    ]

    for pattern in attachment_patterns:
        matches = re.findall(pattern, section_text, re.IGNORECASE)
        for match in matches:
            # 파일명 분리 (쉼표, 세미콜론, 줄바꿈으로 구분)
            files = re.split(r'[,;]', match)
            for f in files:
                f = f.strip()
                if f and len(f) > 1:
                    result["attachments"].append(f)

    # 파일 확장자로 첨부파일 추가 탐지
    file_pattern = r'[\w가-힣\-_]+\.(pdf|xlsx?|docx?|hwp|jpg|jpeg|png|gif)'
    additional_files = re.findall(file_pattern, section_text, re.IGNORECASE)
    for ext in additional_files:
        # 전체 파일명 찾기
        full_pattern = rf'([\w가-힣\-_]+\.{ext})'
        full_matches = re.findall(full_pattern, section_text, re.IGNORECASE)
        for fm in full_matches:
            if fm not in result["attachments"]:
                result["attachments"].append(fm)

    return result


def main():
    parser = argparse.ArgumentParser(
        description="PDF 신청서에서 '2. 조사의뢰 정보' 섹션 데이터를 추출합니다."
    )
    parser.add_argument(
        "--pdf_path",
        type=str,
        required=True,
        help="추출할 PDF 파일의 경로"
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="JSON 출력을 보기 좋게 포맷팅"
    )

    args = parser.parse_args()

    # PDF 파일 존재 확인
    pdf_path = Path(args.pdf_path)
    if not pdf_path.exists():
        print(json.dumps({"error": f"파일을 찾을 수 없습니다: {args.pdf_path}"}, ensure_ascii=False))
        sys.exit(1)

    if not pdf_path.suffix.lower() == ".pdf":
        print(json.dumps({"error": "PDF 파일이 아닙니다."}, ensure_ascii=False))
        sys.exit(1)

    # PDF에서 텍스트 추출
    text = extract_text_from_pdf(str(pdf_path))

    if not text.strip():
        print(json.dumps({"error": "PDF에서 텍스트를 추출할 수 없습니다."}, ensure_ascii=False))
        sys.exit(1)

    # 데이터 파싱
    result = parse_investigation_info(text)

    # JSON 출력
    if args.pretty:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
