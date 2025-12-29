"""
Statista Scraper Script for Claude Skills
"""

import json
import sys
from pathlib import Path

# Add parent directories to path to import scraper modules
sys.path.append(str(Path(__file__).parent.parent.parent.parent.parent))

from statista_scraper_v3 import (
    load_markets,
    load_regions,
    find_market_by_name,
    find_region_by_name
)
from statista_scraper_core import StatistaScraper


def scrape_market_data(market_name: str, region_name: str) -> dict:
    """
    Scrape market data from Statista.

    Args:
        market_name: Name of the market (e.g., "Coffee", "Wine")
        region_name: Name of the region (e.g., "South Korea", "United States")

    Returns:
        Dictionary with scraping results
    """
    try:
        # Load markets and regions from project root
        base_path = Path(__file__).parent.parent.parent.parent.parent
        markets = load_markets(str(base_path / "market_list.json"))
        regions = load_regions(str(base_path / "region_list.json"))

        if not markets or not regions:
            return {
                "success": False,
                "error": "Failed to load market or region lists"
            }

        # Find market and region
        selected_market = find_market_by_name(markets, market_name)
        selected_region = find_region_by_name(regions, region_name)

        if not selected_market:
            available_markets = [m["name"] for m in markets[:10]]
            return {
                "success": False,
                "error": f"Market '{market_name}' not found. Available markets include: {', '.join(available_markets)}..."
            }

        if not selected_region:
            available_regions = [r["name"] for r in regions[:10]]
            return {
                "success": False,
                "error": f"Region '{region_name}' not found. Available regions include: {', '.join(available_regions)}..."
            }

        # Initialize scraper
        scraper = StatistaScraper()

        # Scrape data
        result = scraper.scrape(
            market=selected_market,
            region=selected_region
        )

        return result

    except Exception as e:
        return {
            "success": False,
            "error": f"Scraping failed: {str(e)}"
        }


def format_result_for_display(result: dict) -> str:
    """스크래핑 결과를 표시 형식으로 포맷팅."""
    if not result.get("success"):
        return f"오류: {result.get('error', '알 수 없는 오류')}"

    output_lines = []
    output_lines.append("=" * 80)
    output_lines.append("STATISTA 시장 데이터 보고서")
    output_lines.append("=" * 80)
    output_lines.append("")
    output_lines.append(f"시장: {result['market']}")
    output_lines.append(f"지역: {result['region']}")
    output_lines.append(f"출처 URL: {result['url']}")
    output_lines.append(f"테이블: {result.get('table_name', 'N/A')}")
    output_lines.append("")

    if result.get("market_definition"):
        output_lines.append("시장 정의")
        output_lines.append("-" * 80)
        output_lines.append(result["market_definition"])
        output_lines.append("")

    if result.get("data_summary"):
        output_lines.append("요약")
        output_lines.append("-" * 80)
        output_lines.append(result["data_summary"])
        output_lines.append("")

    if result.get("excel_file"):
        output_lines.append(f"데이터 저장 위치: {result['excel_file']}")
        output_lines.append("")

    output_lines.append("=" * 80)

    return "\n".join(output_lines)


if __name__ == "__main__":
    # 명령줄 인자 파싱
    if len(sys.argv) < 3:
        print("사용법: uv run scrape.py <시장_이름> <지역_이름>")
        print("예시: uv run scrape.py Coffee 'South Korea'")
        sys.exit(1)

    market_name = sys.argv[1]
    region_name = " ".join(sys.argv[2:])  # 여러 단어로 된 지역 이름 처리

    # 스크래핑 실행
    result = scrape_market_data(market_name, region_name)

    # 결과 출력
    print(format_result_for_display(result))

    # 프로그래매틱 사용을 위한 JSON 출력
    print("\n--- JSON 출력 ---")
    print(json.dumps(result, indent=2, ensure_ascii=False))
