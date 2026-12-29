import re
import openpyxl
import requests
from scrapy.selector import Selector


class MaxFuchsScraper:
    """Scrapes Max Fuchs AG B2B dealer listings across 24 European countries into Excel."""

    COUNTRIES = [
        "DE",
        "AT",
        "BG",
        "CZ",
        "DK",
        "EE",
        "FI",
        "FR",
        "GR",
        "HU",
        "IE",
        "IT",
        "LT",
        "MT",
        "NL",
        "PL",
        "PT",
        "RO",
        "SK",
        "SI",
        "SE",
        "CH",
        "UA",
        "GB",
    ]

    def __init__(self, output_file="Max_fuchs_de.xlsx"):
        self.output_file = output_file
        self.count = 0

    def target_url(self):
        headers = {
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
            "Content-type": "plain/text",
            "Origin": "https://www.max-fuchs.de",
            "Referer": (
                "https://www.max-fuchs.de/grosshandel/"
                "willkommen-in-unserem-b2b-shop-haendlersuche.html"
            ),
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36"
            ),
            "X-HTTP-Request-Version": "0.03",
            "X-Requested-With": "HTTP.Request",
            "sec-ch-ua": '"Google Chrome";v="113", "Chromium";v="113", "Not-A.Brand";v="24"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
        }
        for country in self.COUNTRIES:
            payload = (
                '{"method":"getResult","id":0,"params":["get_result","'
                + str(country)
                + '","country"]}'
            )
            response = requests.post(
                "https://www.max-fuchs.de/cgi-bin/shop2/iboshop.cgi?ajax1290000750,0",
                headers=headers,
                data=payload,
                timeout=30,
            )
            response.raise_for_status()
            self.parsing_excel(response.content, country)

    def parsing_excel(self, html, country):
        decoded_response = html.decode("latin-1")
        resp = Selector(text=decoded_response)
        total_results = resp.xpath("//div[contains(@class,'addressbox')]")
        for result in total_results:
            name = re.sub(
                r"\n", "", str(result.xpath("normalize-space(.//text()[1])").extract_first() or "")
            ).strip()
            owner_name = re.sub(
                r"\n", "", str(result.xpath("normalize-space(.//text()[2])").extract_first() or "")
            ).strip()
            street_address = re.sub(
                r"\n", "", str(result.xpath("normalize-space(.//text()[3])").extract_first() or "")
            ).strip()
            city_zipcode = re.sub(
                r"\n", "", str(result.xpath("normalize-space(.//text()[4])").extract_first() or "")
            ).strip()
            phone = re.sub(
                r"\n", "", str(result.xpath("normalize-space(.//text()[5])").extract_first() or "")
            ).strip()
            website = re.sub(
                r"\n", "", str(result.xpath("normalize-space(.//a/@href)").extract_first() or "")
            ).strip()
            country_code = country

            if "Tel." in city_zipcode:
                phone = city_zipcode
                city_zipcode = None

            if city_zipcode:
                split_parts = city_zipcode.strip().split()
                if len(split_parts) >= 2:
                    zip_code = split_parts[0]
                    city = " ".join(split_parts[1:])
                else:
                    zip_code = None
                    city = city_zipcode
            else:
                city = None
                zip_code = None

            print(
                f"Name: {name}\nOwner: {owner_name}\nStreet Address: {street_address}\n"
                f"City: {city}\nZip Code: {zip_code}\nPhone: {phone}\n"
                f"Website: {website}\nCountry Code: {country_code}\n"
            )

            if self.count == 0:
                workbook = openpyxl.Workbook()
                sheet = workbook.active
                sheet.append(
                    [
                        "Name",
                        "owner_name",
                        "Street Address",
                        "City",
                        "Zip Code",
                        "Phone",
                        "Website",
                        "LOCODE_ISO_3166_1_country_code",
                    ]
                )
            else:
                workbook = openpyxl.load_workbook(self.output_file)
                sheet = workbook.active

            sheet.append(
                [
                    name,
                    owner_name,
                    street_address,
                    city,
                    zip_code,
                    phone,
                    website,
                    country_code,
                ]
            )
            self.count += 1
            workbook.save(self.output_file)
            print("Data saved in Excel:", self.count)


if __name__ == "__main__":
    scraper = MaxFuchsScraper()
    scraper.target_url()
