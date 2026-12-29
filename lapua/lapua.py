import csv
import re
import time
import requests
from scrapy.selector import Selector


class LapuaScraper:
    """Scrapes Lapua international distributor listings into CSV."""

    def __init__(self, output_file="Lapua.csv"):
        self.output_file = output_file
        self.count = 0

    def target_url(self, url):
        time.sleep(5)
        headers = {
            "authority": "www.lapua.com",
            "accept": (
                "text/html,application/xhtml+xml,application/xml;q=0.9,"
                "image/avif,image/webp,image/apng,*/*;q=0.8"
            ),
            "accept-language": "en-US,en;q=0.9",
            "cache-control": "max-age=0",
            "sec-ch-ua": '"Google Chrome";v="113", "Chromium";v="113", "Not-A.Brand";v="24"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1",
            "user-agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36"
            ),
        }

        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        self.parse_distributors(response.text)

    def parse_distributors(self, html):
        resp = Selector(text=html)
        distributors = resp.xpath("//div[contains(@class,'distributors-item country-')]")
        for distributor in distributors:
            name = distributor.xpath("normalize-space(.//h5/text())").extract_first()
            address = distributor.xpath(
                "(.//div[@class='content_dist_row']/text())[1]"
            ).extract_first()
            website = distributor.xpath(".//a/@href").extract_first()
            telephone_mail = distributor.xpath(
                "(.//div[@class='content_dist_row']/text())[2]"
            ).extract_first()

            email = ""
            match = re.search(
                r"(\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b)",
                str(telephone_mail or ""),
            )
            if match:
                email = match.group(1)

            telephone = str(telephone_mail or "").replace(email, "").strip()
            parts = [part.strip() for part in str(address or "").split(",")]
            if len(parts) >= 3:
                city = parts[0]
                zip_code = parts[-2]
                state = parts[-1]
            else:
                city = str(address or "")
                zip_code = None
                state = None

            print(
                f"\nName: {name}\nAddress: {address}\nCity: {city}\nState: {state}\n"
                f"Zip: {zip_code}\nWebsite: {website}\nTelephone: {telephone}\nEmail: {email}"
            )

            with open(self.output_file, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                if self.count == 0:
                    writer.writerow(
                        [
                            "Name",
                            "Address",
                            "City",
                            "State",
                            "Zip",
                            "Website",
                            "Telephone",
                            "Email",
                        ]
                    )
                writer.writerow(
                    [name, address, city, state, zip_code, website, telephone, email]
                )
                self.count += 1
                print("Data saved in CSV:", self.count)


if __name__ == "__main__":
    scraper = LapuaScraper()
    scraper.target_url("https://www.lapua.com/contact/distributors/")
