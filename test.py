import requests
from bs4 import BeautifulSoup

def get_hs_code_info(search_val: str, country_code: str = "KR") -> list[dict]:
    """
    관세청 UNIPASS에서 HS 코드 정보를 조회
    
    Args:
        search_val: HS 코드 (예: "190190", "1901909099")
        country_code: 국가 코드 (KR, JP, US, CN, EU 등)
    
    Returns:
        [{"hs_code": "...", "name_kr": "...", "name_orig": "..."}, ...]
    """
    # 한국과 외국은 다른 엔드포인트 사용
    if country_code == "KR":
        url = "https://unipass.customs.go.kr/clip/hsinfosrch/openULS0201005Q.do"
        data = {
            "cntyCd": country_code,
            "searchVal": search_val
        }
    else:
        url = "https://unipass.customs.go.kr/clip/hsinfosrch/openULS0201016Q.do"
        data = {
            "cntyCd": country_code,
            "searchVal": search_val,
            "tabTpcd": "3",
            "manlOrgnTpcd": "01"
        }
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "isajax": "true",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": "https://unipass.customs.go.kr/clip/index.do",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    response = requests.post(url, data=data, headers=headers)
    response.encoding = 'utf-8'
    
    soup = BeautifulSoup(response.text, 'html.parser')
    tbody = soup.find('tbody', id='tblLstBody')
    
    if not tbody:
        return []
    
    items = []
    for row in tbody.find_all('tr'):
        cells = row.find_all('td')
        if len(cells) < 5:
            continue
        
        # HS 코드 추출 (한국/외국 다른 input name 사용)
        if country_code == "KR":
            hidden_input = row.find('input', {'name': 'hsSgn_Mn'})
        else:
            hidden_input = row.find('input', {'name': 'rfinHsSgn_Mn'})
        
        hs_code = hidden_input.get('value', '') if hidden_input else ""
        
        # 품명 추출
        name_kr = cells[3].get_text(strip=True)
        name_orig = cells[4].get_text(strip=True)  # 영문 또는 원문(일본어 등)
        
        items.append({
            "hs_code": hs_code,
            "name_kr": name_kr,
            "name_orig": name_orig
        })
    
    return items


def format_for_llm(items: list[dict]) -> str:
    """LLM이 이해하기 쉬운 텍스트 형식으로 변환"""
    lines = []
    for item in items:
        if item['hs_code']:  # HS 코드가 있는 항목만
            lines.append(f"{item['hs_code']}: {item['name_kr']} [{item['name_orig']}]")
    return "\n".join(lines)


# 사용 예시
if __name__ == "__main__":
    # 한국
    print("=== 한국 ===")
    result_kr = get_hs_code_info("190190", "KR")
    print(format_for_llm(result_kr))
    
    print("\n=== 일본 ===")
    result_jp = get_hs_code_info("190190", "JP")
    print(format_for_llm(result_jp))
# ```

# **출력 예시 (일본):**
# ```
# 190190131: - - "기타 유제품의 풀링 할당량"에 대하여 [- その他の乳製品に係る共通の限度数量以内のもの]
# 190190132: - - 기타 [- その他のもの]
# 190190136: - - "기타 유제품의 풀링 할당량"에 대하여 [- その他の乳製品に係る共通の限度数量以内のもの]
# ...