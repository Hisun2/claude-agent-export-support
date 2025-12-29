"""
Core Statista Scraper functionality with Chrome debug mode support
"""

from playwright.sync_api import sync_playwright, Error, Browser, BrowserContext, Page
import time
import pandas as pd
import json
import subprocess
import psutil
from pathlib import Path
from typing import Dict, Any, Optional, List


class ChromeDebugManager:
    """Manages Chrome browser in debug mode."""

    def __init__(
        self,
        debug_port: int = 9222,
        user_data_dir: str = "C:\\chrome_debug_profile",
        chrome_executable: str = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
    ):
        self.debug_port = debug_port
        self.user_data_dir = user_data_dir
        self.chrome_executable = chrome_executable

    def is_chrome_debug_running(self) -> bool:
        """Check if Chrome is running in debug mode."""
        for proc in psutil.process_iter(['name', 'cmdline']):
            try:
                if proc.info['name'] == 'chrome.exe':
                    cmdline = proc.info.get('cmdline', [])
                    if any(f'--remote-debugging-port={self.debug_port}' in arg for arg in cmdline):
                        return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False

    def start_chrome_debug(self) -> bool:
        """Start Chrome in debug mode if not already running."""
        if self.is_chrome_debug_running():
            print(f"Chrome debug mode already running on port {self.debug_port}")
            return True

        try:
            print(f"Starting Chrome in debug mode on port {self.debug_port}...")
            subprocess.Popen([
                self.chrome_executable,
                f'--remote-debugging-port={self.debug_port}',
                f'--user-data-dir={self.user_data_dir}'
            ])
            time.sleep(3)  # Wait for Chrome to start
            return True
        except Exception as e:
            print(f"Failed to start Chrome: {e}")
            return False


class StatistaScraper:
    """Main scraper class for Statista data."""

    def __init__(
        self,
        debug_port: int = 9222,
        user_data_dir: str = "C:\\chrome_debug_profile",
        chrome_executable: str = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
    ):
        self.chrome_manager = ChromeDebugManager(
            debug_port=debug_port,
            user_data_dir=user_data_dir,
            chrome_executable=chrome_executable
        )
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

    def connect(self) -> bool:
        """Connect to Chrome browser."""
        try:
            # Ensure Chrome is running in debug mode
            if not self.chrome_manager.start_chrome_debug():
                return False

            # Connect with Playwright
            self.playwright = sync_playwright().start()

            try:
                print("Connecting to Chrome debug port...")
                self.browser = self.playwright.chromium.connect_over_cdp(
                    f"http://localhost:{self.chrome_manager.debug_port}"
                )
                self.context = self.browser.contexts[0]
                self.page = self.context.new_page()
                print("Connected to existing Chrome browser!")
                return True

            except Exception as e:
                print(f"Failed to connect to debug port: {e}")
                print("Launching new browser...")
                self.browser = self.playwright.chromium.launch(headless=False)
                self.context = self.browser.new_context()
                self.page = self.context.new_page()
                return True

        except Exception as e:
            print(f"Failed to connect to browser: {e}")
            return False

    def close(self):
        """Close browser connection."""
        try:
            if self.page:
                self.page.close()
            if self.browser and not self.browser.is_connected():
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
        except Exception as e:
            print(f"Error closing browser: {e}")

    def handle_cookies(self):
        """Handle cookie consent banner."""
        try:
            cookie_button = self.page.locator("button:has-text('Accept all cookies')").first
            if cookie_button.is_visible(timeout=3000):
                cookie_button.click()
                print("Accepted cookies.")
                time.sleep(1)
        except Exception as e:
            print(f"Cookie handling skipped: {e}")

    def scrape(
        self,
        market: Dict[str, Any],
        region: Dict[str, Any],
        table_index: int = 0
    ) -> Dict[str, Any]:
        """
        Scrape data from Statista.

        Args:
            market: Market dictionary with 'name' and 'abbreviation'
            region: Region dictionary with 'name' and 'abbreviation'
            table_index: Index of the table to scrape (default: 0 for first table)

        Returns:
            Dictionary with scraping results
        """
        if not self.page:
            if not self.connect():
                return {
                    "success": False,
                    "error": "Failed to connect to browser"
                }

        try:
            # Build URL
            market_path = market['abbreviation']
            region_path = region['abbreviation']
            target_url = f"https://www.statista.com/outlook/cmo/{market_path}/{region_path}#revenue"

            print(f"Navigating to: {target_url}")

            # Navigate to page
            try:
                self.page.goto(target_url, timeout=30000)
            except Error as e:
                if "interrupted by another navigation" in str(e):
                    print("Page redirected during navigation")
                else:
                    raise e

            self.page.wait_for_load_state("domcontentloaded")

            # Check for login redirect
            if "login" in self.page.url or "register" in self.page.url:
                return {
                    "success": False,
                    "error": f"Redirected to login page. Please log in to Statista first in the Chrome browser. URL: {self.page.url}"
                }

            self.page.wait_for_load_state("networkidle")
            self.handle_cookies()

            # Wait for table buttons
            self.page.wait_for_selector("#table", state="attached", timeout=10000)
            table_buttons = self.page.locator("#table").all()

            if not table_buttons:
                return {
                    "success": False,
                    "error": "No table buttons found on the page"
                }

            print(f"Found {len(table_buttons)} table options")

            # Click the requested table button
            if table_index >= len(table_buttons):
                table_index = 0

            target_btn = table_buttons[table_index]
            target_btn.scroll_into_view_if_needed()
            target_btn.click()
            time.sleep(3)

            # Wait for table to load
            try:
                self.page.wait_for_selector("div[scrollable='true'] table", state="visible", timeout=5000)
            except:
                self.page.wait_for_selector("table", state="visible", timeout=5000)

            time.sleep(1)

            # Extract market definition
            market_definition = self._extract_market_definition()

            # Extract table data
            table_data = self._extract_table_data()

            if table_data["success"]:
                # Save to Excel
                excel_file = self._save_to_excel(
                    table_data["dataframe"],
                    market["name"],
                    region["name"]
                )

                return {
                    "success": True,
                    "market": market["name"],
                    "region": region["name"],
                    "url": target_url,
                    "market_definition": market_definition,
                    "table_name": table_data.get("table_name", "Unknown"),
                    "data_summary": self._create_data_summary(table_data["dataframe"]),
                    "data": table_data["data"],
                    "excel_file": excel_file
                }
            else:
                return table_data

        except Exception as e:
            return {
                "success": False,
                "error": f"Scraping error: {str(e)}"
            }

    def _extract_table_data(self) -> Dict[str, Any]:
        """Extract data from the current table."""
        try:
            # Find table
            table = self.page.locator("div[scrollable='true'] table")

            if not table.is_visible():
                table = self.page.locator("table").first

            if not table.is_visible():
                return {
                    "success": False,
                    "error": "Table not found"
                }

            # Extract headers
            headers = table.locator("thead th").all_inner_texts()
            headers = [h.strip() for h in headers]
            if headers and not headers[0]:
                headers[0] = "Category"

            # Extract rows
            rows = table.locator("tbody tr")
            row_count = rows.count()

            data = []
            for i in range(row_count):
                row = rows.nth(i)
                cells = row.locator("th, td").all_inner_texts()
                cells = [c.strip() for c in cells]
                if cells:
                    data.append(cells)

            # Create DataFrame
            if data:
                # Adjust column count if needed
                if len(data[0]) != len(headers):
                    if len(headers) < len(data[0]):
                        headers += [f"Col_{k}" for k in range(len(headers), len(data[0]))]
                    else:
                        headers = headers[:len(data[0])]

                df = pd.DataFrame(data, columns=headers)

                # Convert to list of dictionaries for JSON serialization
                data_list = df.to_dict('records')

                return {
                    "success": True,
                    "dataframe": df,
                    "data": data_list,
                    "headers": headers,
                    "row_count": len(data)
                }
            else:
                return {
                    "success": False,
                    "error": "No data extracted from table"
                }

        except Exception as e:
            return {
                "success": False,
                "error": f"Table extraction error: {str(e)}"
            }

    def _save_to_excel(self, df: pd.DataFrame, market_name: str, region_name: str) -> str:
        """Save DataFrame to Excel file."""
        safe_market = "".join([c if c.isalnum() else "_" for c in market_name])
        safe_region = "".join([c if c.isalnum() else "_" for c in region_name])
        filename = f"statista_{safe_market}_{safe_region}.xlsx"

        df.to_excel(filename, index=False)
        print(f"Saved to: {filename}")

        return filename

    def _extract_market_definition(self) -> str:
        """Extract market definition from the page."""
        try:
            # Find all elements matching the selector
            definition_divs = self.page.locator("div.my-3.flex.flex-col.px-3.md\\:my-2").all()

            if not definition_divs:
                print("No market definition divs found")
                return ""

            # Get the first element
            first_div = definition_divs[0]

            # Extract all <p> tag texts
            p_tags = first_div.locator("p").all()

            if not p_tags:
                print("No <p> tags found in market definition div")
                return ""

            # Concatenate all paragraph texts
            definition_texts = []
            for p in p_tags:
                text = p.inner_text().strip()
                if text:
                    definition_texts.append(text)

            market_definition = "\n".join(definition_texts)
            print(f"Extracted market definition: {market_definition[:100]}...")

            return market_definition

        except Exception as e:
            print(f"Failed to extract market definition: {e}")
            return ""

    def _create_data_summary(self, df: pd.DataFrame) -> str:
        """Create a human-readable summary of the data."""
        summary_lines = []

        summary_lines.append(f"Total rows: {len(df)}")
        summary_lines.append(f"Total columns: {len(df.columns)}")
        summary_lines.append(f"Columns: {', '.join(df.columns)}")

        # Add sample data
        summary_lines.append("\nSample data (first 5 rows):")
        summary_lines.append(df.head().to_string())

        # Add basic statistics if numeric columns exist
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary_lines.append("\nNumeric column statistics:")
            summary_lines.append(df[numeric_cols].describe().to_string())

        return "\n".join(summary_lines)


# For standalone usage
if __name__ == "__main__":
    from statista_scraper_v3 import load_markets, load_regions, find_market_by_name, find_region_by_name

    # Load data
    markets = load_markets("market_list.json")
    regions = load_regions("region_list.json")

    # Find market and region
    market = find_market_by_name(markets, "Coffee")
    region = find_region_by_name(regions, "South Korea")

    if market and region:
        # Scrape data
        with StatistaScraper() as scraper:
            result = scraper.scrape(market=market, region=region)

            if result["success"]:
                print("\nScraping successful!")
                print(f"Data saved to: {result['excel_file']}")
                print("\nSummary:")
                print(result["data_summary"])
            else:
                print(f"\nScraping failed: {result['error']}")
    else:
        print("Market or region not found")
