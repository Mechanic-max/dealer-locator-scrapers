import re
import time
import openpyxl
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


class DupleksScraper:
    """Scrapes DDupleks dealer markers from an embedded Google My Maps viewer."""

    def __init__(self, output_file="Dataset_for_Dupleks.xlsx"):
        self.output_file = output_file
        self.driver = None
        self.count = 0

    def start(self):
        options = Options()
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        options.add_argument("start-maximized")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        self.driver = webdriver.Chrome(options=options)

    def target_url(self, url):
        self.driver.get(url)
        time.sleep(5)
        self.click_tab_for_details()

    def scrap(self):
        html = self.driver.page_source
        resp = Selector(text=html)
        name = resp.xpath(
            'normalize-space(//div[@class="qqvbed-p83tee-lTBxed"]/text())'
        ).extract_first()
        address = str(
            resp.xpath(
                "normalize-space(//div[@class='fO2voc-jRmmHf-MZArnb-Q7Zjwb']/text())"
            ).extract_first()
            or ""
        )
        if not address:
            address = str(
                resp.xpath(
                    "normalize-space(((//div[@class='qqvbed-p83tee-lTBxed'])[2]/text())[1])"
                ).extract_first()
                or ""
            )

        street_address = address
        zip_code = None
        city = None
        country = None

        match = re.search(
            r"(.+),\s*(\d{4,6}|[A-Z]+\s*\d+)\s*([^,]+),\s*([^,]+)", address
        )
        if match:
            street_address = match.group(1).strip()
            zip_code = match.group(2).strip()
            city = match.group(3).strip()
            country = match.group(4).strip()
        else:
            match = re.search(
                r"(^[^\,]+)\,\s*([^\,]+)\,\s*(\w+\-\d+)\,\s*(\w+)\,\s*Tel\.\:\s*(\d+)",
                address,
            )
            if match:
                street_address = match.group(1).strip()
                zip_code = match.group(2).strip()
                city = match.group(3).strip()
                country = match.group(4).strip()
            else:
                match = re.search(
                    r"(^[^\,]+)\,\s*([^\,]+)\,\s*(\w+\-\d+)\,\s*(\w+)", address
                )
                if match:
                    street_address = match.group(1).strip()
                    city = match.group(2).strip()
                    zip_code = match.group(3).strip()
                    country = match.group(4).strip()
                else:
                    match = re.search(
                        r"(^[^\,]+)\,\s*([^\,]+)\,\s*([^\,]+)\,\s*(\w+)", address
                    )
                    if match:
                        street_address = match.group(1).strip()
                        zip_code = match.group(2).strip()
                        city = match.group(3).strip()
                        country = match.group(4).strip()
                    else:
                        match = re.search(
                            r"(^[^\,]+)\,\s*([^\,]+)\,\s*(\w+\-\d+)", address
                        )
                        if match:
                            street_address = match.group(1).strip()
                            zip_code = match.group(2).strip()
                            city = match.group(3).strip()
                        else:
                            match = re.search(
                                r"(^[^\,]+)\,\s*([^\,]+)\,\s*([^\,]+)", address
                            )
                            if match:
                                street_address = match.group(1).strip()
                                zip_code = match.group(2).strip()
                                country = match.group(3).strip()

        telephone = resp.xpath(
            "normalize-space(//div[@class='fO2voc-jRmmHf-MZArnb-Q7Zjwb']"
            "/following-sibling::div[1]/text())"
        ).extract_first()
        if not telephone:
            telephone = resp.xpath(
                "normalize-space(((//div[@class='qqvbed-p83tee-lTBxed'])[2]/text())[2])"
            ).extract_first()
        website = resp.xpath(
            "normalize-space((//div[@class='fO2voc-jRmmHf-MZArnb-Q7Zjwb']"
            "/following-sibling::div/a)[1]/@href)"
        ).extract_first()
        if not website:
            website = resp.xpath(
                "normalize-space((//div[@class='qqvbed-p83tee-lTBxed'])[2]/a/@href)"
            ).extract_first()

        print(
            f"Name: {name}\nStreet address: {street_address}\nZip code: {zip_code}\n"
            f"City: {city}\nCountry: {country}\nTelephone: {telephone}\nWebsite: {website}"
        )

        if self.count == 0:
            workbook = openpyxl.Workbook()
            sheet = workbook.active
            sheet.append(
                [
                    "Name",
                    "Street Address",
                    "City",
                    "Zip code",
                    "Country",
                    "Phone",
                    "Website",
                ]
            )
        else:
            workbook = openpyxl.load_workbook(self.output_file)
            sheet = workbook.active

        sheet.append(
            [name, street_address, city, zip_code, country, telephone, website]
        )
        self.count += 1
        workbook.save(self.output_file)
        print("Data saved in Excel:", self.count)

    def click_tab_for_details(self):
        total_elements = self.driver.find_elements(
            By.XPATH,
            '//div[contains(@class,"HzV7m-pbTTYe-ibnC6b pbTTYe-ibnC6b-d6wfac")]',
        )
        for idx in range(1, len(total_elements)):
            element = self.driver.find_elements(
                By.XPATH,
                '//div[contains(@class,"HzV7m-pbTTYe-ibnC6b pbTTYe-ibnC6b-d6wfac")]',
            )[idx]
            self.driver.execute_script("arguments[0].click();", element)
            time.sleep(3)
            self.scrap()
            back_element = self.driver.find_element(
                By.XPATH,
                '//div[@class="U26fgb mUbCce p9Nwte HzV7m-tJHJj-LgbsSe qqvbed-a4fUwd-LgbsSe M9Bg4d"]',
            )
            self.driver.execute_script("arguments[0].click();", back_element)
            time.sleep(3)

    def close(self):
        if self.driver:
            self.driver.quit()
            self.driver = None


if __name__ == "__main__":
    map_url = (
        "https://www.google.com/maps/d/u/0/viewer"
        "?mid=1kGb97fFyrZ1Q1sxVudTWpqW3rf0&ll=52.544618140544465%2C20.53792999036868&z=5"
    )
    scraper = DupleksScraper()
    scraper.start()
    try:
        scraper.target_url(map_url)
    finally:
        scraper.close()
