#!/usr/bin/env python3
"""
Google Drive PDF Handler

Google Drive 링크에서 PDF 파일을 다운로드하고 유효성을 검증합니다.

Usage:
    echo '{"gdrive_link": "https://...", "local_path": "..."}' | python gdrive_handler.py
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, parse_qs

import requests
from PyPDF2 import PdfReader


def extract_file_id(gdrive_link: str) -> Optional[str]:
    """
    Google Drive 링크에서 파일 ID를 추출합니다.

    지원 형식:
    - https://drive.google.com/file/d/FILE_ID/view
    - https://drive.google.com/file/d/FILE_ID/view?usp=sharing
    - https://drive.google.com/open?id=FILE_ID
    - https://drive.google.com/uc?id=FILE_ID
    """
    if not gdrive_link:
        return None

    # 패턴 1: /file/d/FILE_ID/ 형식
    pattern1 = r'/file/d/([a-zA-Z0-9_-]+)'
    match = re.search(pattern1, gdrive_link)
    if match:
        return match.group(1)

    # 패턴 2: id=FILE_ID 쿼리 파라미터 형식
    parsed = urlparse(gdrive_link)
    query_params = parse_qs(parsed.query)
    if 'id' in query_params:
        return query_params['id'][0]

    return None


def download_file_from_gdrive(file_id: str, destination: str) -> tuple[bool, int, Optional[str]]:
    """
    Google Drive에서 파일을 다운로드합니다.

    Returns:
        tuple: (성공 여부, 파일 크기, 에러 메시지)
    """
    # 직접 다운로드 URL
    url = f"https://drive.google.com/uc?export=download&id={file_id}"

    session = requests.Session()

    try:
        response = session.get(url, stream=True, timeout=60)
        response.raise_for_status()

        # 대용량 파일의 경우 확인 토큰 처리
        for key, value in response.cookies.items():
            if key.startswith('download_warning'):
                url = f"https://drive.google.com/uc?export=download&confirm={value}&id={file_id}"
                response = session.get(url, stream=True, timeout=60)
                response.raise_for_status()
                break

        # 파일 저장
        destination_path = Path(destination)
        destination_path.parent.mkdir(parents=True, exist_ok=True)

        with open(destination_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=32768):
                if chunk:
                    f.write(chunk)

        file_size = destination_path.stat().st_size
        return True, file_size, None

    except requests.exceptions.Timeout:
        return False, 0, "Download timeout exceeded"
    except requests.exceptions.HTTPError as e:
        return False, 0, f"HTTP error: {e.response.status_code}"
    except requests.exceptions.RequestException as e:
        return False, 0, f"Download failed: {str(e)}"
    except IOError as e:
        return False, 0, f"File write error: {str(e)}"


def validate_pdf(file_path: str) -> tuple[bool, Optional[str]]:
    """
    파일이 유효한 PDF인지 검증합니다.

    Returns:
        tuple: (유효 여부, 에러 메시지)
    """
    try:
        # 1. 파일 존재 확인
        if not os.path.exists(file_path):
            return False, "File does not exist"

        # 2. PDF 헤더 확인 (%PDF-)
        with open(file_path, 'rb') as f:
            header = f.read(5)
            if header != b'%PDF-':
                return False, "Invalid PDF header"

        # 3. PyPDF2로 구조 검증
        reader = PdfReader(file_path)
        num_pages = len(reader.pages)

        if num_pages == 0:
            return False, "PDF has no pages"

        return True, None

    except Exception as e:
        return False, f"PDF validation error: {str(e)}"


def handle_gdrive_pdf(gdrive_link: str, local_path: str) -> dict:
    """
    Google Drive에서 PDF를 다운로드하고 검증합니다.

    Args:
        gdrive_link: Google Drive 공유 링크
        local_path: 저장할 로컬 경로

    Returns:
        dict: 결과 정보
    """
    result = {
        "success": False,
        "file_path": None,
        "file_size": 0,
        "is_valid_pdf": False,
        "error": None
    }

    # 1. 파일 ID 추출
    file_id = extract_file_id(gdrive_link)
    if not file_id:
        result["error"] = "Invalid Google Drive link format"
        return result

    # 2. 파일 다운로드
    success, file_size, error = download_file_from_gdrive(file_id, local_path)
    if not success:
        result["error"] = error
        return result

    result["file_path"] = os.path.abspath(local_path)
    result["file_size"] = file_size

    # 3. PDF 유효성 검증
    is_valid, validation_error = validate_pdf(local_path)
    result["is_valid_pdf"] = is_valid

    if not is_valid:
        result["error"] = validation_error
        # 유효하지 않은 파일 삭제
        try:
            os.remove(local_path)
            result["file_path"] = None
            result["file_size"] = 0
        except:
            pass
        return result

    result["success"] = True
    return result


def main():
    """메인 함수: stdin에서 JSON 입력을 받아 처리합니다."""
    try:
        # stdin에서 JSON 읽기
        input_data = sys.stdin.read().strip()

        if not input_data:
            result = {
                "success": False,
                "file_path": None,
                "file_size": 0,
                "is_valid_pdf": False,
                "error": "No input provided"
            }
            print(json.dumps(result, ensure_ascii=False))
            return

        params = json.loads(input_data)

        # 필수 파라미터 확인
        gdrive_link = params.get("gdrive_link")
        local_path = params.get("local_path")

        if not gdrive_link:
            result = {
                "success": False,
                "file_path": None,
                "file_size": 0,
                "is_valid_pdf": False,
                "error": "Missing required parameter: gdrive_link"
            }
            print(json.dumps(result, ensure_ascii=False))
            return

        if not local_path:
            result = {
                "success": False,
                "file_path": None,
                "file_size": 0,
                "is_valid_pdf": False,
                "error": "Missing required parameter: local_path"
            }
            print(json.dumps(result, ensure_ascii=False))
            return

        # 처리 실행
        result = handle_gdrive_pdf(gdrive_link, local_path)
        print(json.dumps(result, ensure_ascii=False))

    except json.JSONDecodeError as e:
        result = {
            "success": False,
            "file_path": None,
            "file_size": 0,
            "is_valid_pdf": False,
            "error": f"Invalid JSON input: {str(e)}"
        }
        print(json.dumps(result, ensure_ascii=False))
    except Exception as e:
        result = {
            "success": False,
            "file_path": None,
            "file_size": 0,
            "is_valid_pdf": False,
            "error": f"Unexpected error: {str(e)}"
        }
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
