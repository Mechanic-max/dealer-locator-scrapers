import csv
import json
import re
import time
import openpyxl
import requests


class MyLabRadarScraper:
    """Scrapes MyLabRadar dealer locations via WordPress store_search AJAX endpoint."""

    def __init__(
        self,
        input_csv="all_countries_lat_long.csv",
        output_file="Mylabradar_dealers.xlsx",
    ):
        self.input_csv = input_csv
        self.output_file = output_file
        self.count = 0

    def read_input(self):
        with open(self.input_csv, "r", encoding="utf-8") as input_file:
            reader = csv.reader(input_file, delimiter=",")
            next(reader, None)  # Skip header row
            for row in reader:
                latitude = str(row[1]).strip()
                longitude = str(row[2]).strip()
                url = (
                    "https://mylabradar.com/wp-admin/admin-ajax.php"
                    f"?lang=en&action=store_search&lat={latitude}&lng={longitude}&max_results=100"
                )
                print("Querying URL:", url)
                self.target_url(url)

    def target_url(self, url):
        time.sleep(5)
        headers = {
            "authority": "mylabradar.com",
            "accept": "*/*",
            "accept-language": "en-US,en;q=0.9",
            "referer": "https://mylabradar.com/dealer-locator/",
            "sec-ch-ua": '"Google Chrome";v="113", "Chromium";v="113", "Not-A.Brand";v="24"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "user-agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36"
            ),
            "x-requested-with": "XMLHttpRequest",
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        self.parsing_excel(response.content)

    def parsing_excel(self, resp):
        stores = json.loads(resp)
        for store in stores:
            address = store.get("address")
            description = store.get("description")
            store_name = store.get("store")
            store_id = store.get("id")
            address2 = store.get("address2")
            city = store.get("city")
            state = store.get("state")
            zip_code = store.get("zip")
            country = store.get("country")
            latitude = store.get("lat")
            longitude = store.get("lng")
            phone = store.get("phone")
            fax = store.get("fax")
            email = store.get("email")
            hours = store.get("hours")
            url = store.get("url")

            times_list = []
            if hours:
                times_list = re.findall(r"<time>(.*?)<\/time>", str(hours))

            print(
                f"\nStore: {store_name} (ID: {store_id})\nAddress: {address}\n"
                f"City: {city}, {state} {zip_code}, {country}\nPhone: {phone} | URL: {url}"
            )

            if self.count == 0:
                workbook = openpyxl.Workbook()
                sheet = workbook.active
                sheet.append(
                    [
                        "Address",
                        "Description",
                        "Store",
                        "ID",
                        "Address2",
                        "City",
                        "State",
                        "Zip",
                        "Country",
                        "Latitude",
                        "Longitude",
                        "Phone",
                        "fax",
                        "email",
                        "hours",
                        "URL",
                    ]
                )
            else:
                workbook = openpyxl.load_workbook(self.output_file)
                sheet = workbook.active

            sheet.append(
                [
                    address,
                    description,
                    store_name,
                    store_id,
                    address2,
                    city,
                    state,
                    zip_code,
                    country,
                    latitude,
                    longitude,
                    phone,
                    fax,
                    email,
                    ", ".join(times_list),
                    url,
                ]
            )
            self.count += 1
            workbook.save(self.output_file)
            print("Data saved in Excel:", self.count)


if __name__ == "__main__":
    scraper = MyLabRadarScraper()
    scraper.read_input()
