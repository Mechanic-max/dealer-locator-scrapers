import argparse
import json
import re
import time
import openpyxl
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


COUNTRY_CONFIGS = {
    "belgium": {
        "url_template": (
            "https://www.campingaz.nl/on/demandware.store/Sites-campingazbx-Site/"
            "nl_NL/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=50.503887&long=4.469936"
        ),
        "start_page": 1,
        "end_page": 63,
        "output_file": "Campingaz_belgium.xlsx",
    },
    "czech_republic": {
        "url_template": (
            "https://www.campingaz.cz/on/demandware.store/Sites-campingazcz-Site/"
            "cs_CZ/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=49.81749199999999&long=15.472962"
        ),
        "start_page": 1,
        "end_page": 44,
        "output_file": "Campingaz_czech.xlsx",
    },
    "denmark": {
        "url_template": (
            "https://www.campingaz.nl/on/demandware.store/Sites-campingazbx-Site/"
            "en_BE/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=56.26392&long=9.501785"
        ),
        "start_page": 1,
        "end_page": 24,
        "output_file": "Campingaz_denmark.xlsx",
    },
    "spain": {
        "url_template": (
            "https://www.campingaz.es/on/demandware.store/Sites-campingazes-Site/"
            "es_ES/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=40.416775&long=-3.703790"
        ),
        "start_page": 1,
        "end_page": 13,
        "output_file": "Campingaz_ESP.xlsx",
    },
    "france": {
        "url_template": (
            "https://www.campingaz.fr/on/demandware.store/Sites-campingazfr-Site/"
            "fr_FR/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=46.227638&long=2.213749"
        ),
        "start_page": 1,
        "end_page": 26,
        "output_file": "Campingaz_FR.xlsx",
    },
    "italy": {
        "url_template": (
            "https://www.campingaz.it/on/demandware.store/Sites-campingazit-Site/"
            "it_IT/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=41.902782&long=12.496366"
        ),
        "start_page": 1,
        "end_page": 10,
        "output_file": "Campingaz_IT.xlsx",
    },
    "netherlands": {
        "url_template": (
            "https://www.campingaz.nl/on/demandware.store/Sites-campingazbx-Site/"
            "en_BE/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=52.132633&long=5.291265999999999"
        ),
        "start_page": 1,
        "end_page": 24,
        "output_file": "Campingaz_Netherlands.xlsx",
    },
    "portugal": {
        "url_template": (
            "https://www.campingaz.es/on/demandware.store/Sites-campingazes-Site/"
            "pt_PT/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=39.39987199999999&long=-8.224454"
        ),
        "start_page": 1,
        "end_page": 24,
        "output_file": "Campingaz_portugal.xlsx",
    },
    "switzerland": {
        "url_template": (
            "https://www.campingaz.ch/on/demandware.store/Sites-campingazch-Site/"
            "fr_CH/Stores-ShowAjax?showMap=true&radius=150&category=&pageNumber={page}"
            "&lat=46.818188&long=8.227511999999999"
        ),
        "start_page": 1,
        "end_page": 24,
        "output_file": "campingaz_Switzerland.xlsx",
    },
    "uk": {
        "url_template": (
            "https://www.campingaz.co.uk/on/demandware.store/Sites-campingazuk-Site/"
            "en_GB/Stores-ShowAjax?category=&lat=51.5072178&long=-0.1275862"
            "&pageNumber={page}&radius=150&showMap=true"
        ),
        "start_page": 1,
        "end_page": 234,
        "output_file": "Campingaz_UK.xlsx",
    },
}

EXCEL_HEADERS = [
    "Store ID",
    "Store Name",
    "Address",
    "City",
    "Postal Code",
    "Latitude",
    "Longitude",
    "Distance",
    "Phone",
    "Country Code",
    "Website",
]


class CampingazScraper:
    """Parameterized scraper for Campingaz European Salesforce Demandware store locators."""

    def __init__(self, headless=False):
        self.headless = headless
        self.driver = None
        self.count = 0

    def start(self):
        options = Options()
        if self.headless:
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-gpu")
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        options.add_argument("start-maximized")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        self.driver = webdriver.Chrome(options=options)

    def close(self):
        if self.driver:
            self.driver.quit()
            self.driver = None

    def scrape_country(self, country_key):
        config = COUNTRY_CONFIGS[country_key]
        output_file = config["output_file"]
        self.count = 0

        print(f"Starting Campingaz scrape for: {country_key}")
        for page in range(config["start_page"], config["end_page"] + 1):
            url = config["url_template"].format(page=page)
            self.target_url(url, output_file)

    def target_url(self, url, output_file):
        print("Currently scraping:", url)
        self.driver.get(url)
        time.sleep(5)
        html = self.driver.page_source
        url_pattern = r'("stores":\s*\[\s*\{[^\]]+\])'
        matches = re.search(url_pattern, str(html))

        if matches:
            resp = "{" + str(matches.group(1)) + "}"
            self.parsing_excel(resp, output_file)

    def parsing_excel(self, resp, output_file):
        payload = json.loads(resp)
        for store in payload.get("stores", []):
            store_id = store.get("ID")
            store_name = store.get("name")
            address = store.get("address1")
            city = store.get("city")
            postal_code = store.get("postalCode")
            latitude = store.get("latitude")
            longitude = store.get("longitude")
            distance = store.get("distance")
            phone = store.get("phone")
            country_code = store.get("countryCode")
            store_website = store.get("storeWebsite")

            print(
                f"Store ID: {store_id}\nStore Name: {store_name}\nAddress: {address}\n"
                f"City: {city}\nPostal Code: {postal_code}\nLatitude: {latitude}\n"
                f"Longitude: {longitude}\nDistance: {distance}\nPhone: {phone}\n"
                f"Country Code: {country_code}\nWebsite: {store_website}\n"
                + "-" * 30
            )

            if self.count == 0:
                workbook = openpyxl.Workbook()
                sheet = workbook.active
                sheet.append(EXCEL_HEADERS)
            else:
                workbook = openpyxl.load_workbook(output_file)
                sheet = workbook.active

            sheet.append(
                [
                    store_id,
                    store_name,
                    address,
                    city,
                    postal_code,
                    latitude,
                    longitude,
                    distance,
                    phone,
                    country_code,
                    store_website,
                ]
            )
            self.count += 1
            workbook.save(output_file)
            print("Data saved in Excel:", self.count)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Scrape Campingaz store locator data for European markets."
    )
    parser.add_argument(
        "--country",
        default="all",
        choices=list(COUNTRY_CONFIGS.keys()) + ["all"],
        help="Target country to scrape, or 'all' to run all 10 configured markets.",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run Chrome in headless mode.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    countries = (
        list(COUNTRY_CONFIGS.keys()) if args.country == "all" else [args.country]
    )

    scraper = CampingazScraper(headless=args.headless)
    scraper.start()
    try:
        for country in countries:
            scraper.scrape_country(country)
    finally:
        scraper.close()
