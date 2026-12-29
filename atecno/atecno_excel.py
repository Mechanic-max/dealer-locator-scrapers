import json
import re
import openpyxl
import requests


class AtecnoExcelScraper:
    """Scrapes A-TEC dealer locations from the CMS JSON feed and exports to Excel."""

    def __init__(self, output_file="Atec_no_dealers.xlsx"):
        self.output_file = output_file
        self.count = 0

    def target_url(self, url):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        self.parsing_excel(response.content)

    def parsing_excel(self, resp):
        payload = json.loads(resp.decode("utf-8"))
        for data in payload.get("data", []):
            name = data.get("name")
            whole_address = data.get("contactAddress")
            phone = data.get("phone")
            web = data.get("websiteUrl")
            email = data.get("publicEmail")

            street_address = None
            city = None
            zip_code = None
            country = None

            match = re.search(
                r"(.+),\s*(\d{4,6}|[A-Z]+\s*\d+)\s*([^,]+),\s*([^,]+)",
                str(whole_address),
            )
            if match:
                street_address = match.group(1).strip()
                zip_code = match.group(2).strip()
                city = match.group(3).strip()
                country = match.group(4).strip()
            else:
                match = re.search(r"(.+)\,\s*(\w+$)", str(whole_address))
                if match:
                    street_address = match.group(1).strip()
                    country = match.group(2).strip()

            print(
                f"\nName: {name}\nStreet Address: {street_address}\nCity: {city}\n"
                f"Zip Code: {zip_code}\nCountry: {country}\nPhone: {phone}\n"
                f"Website: {web}\nEmail: {email}\n"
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
                        "Email",
                    ]
                )
            else:
                workbook = openpyxl.load_workbook(self.output_file)
                sheet = workbook.active

            sheet.append(
                [name, street_address, city, zip_code, country, phone, web, email]
            )
            self.count += 1
            workbook.save(self.output_file)
            print("Data saved in Excel:", self.count)


if __name__ == "__main__":
    scraper = AtecnoExcelScraper()
    urls = ["https://www.a-tec.no/api/cms/feed/dealers"]
    for url in urls:
        scraper.target_url(url)
