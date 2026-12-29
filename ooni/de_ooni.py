import csv
import json
import time
import openpyxl
import requests


class OoniDealerScraper:
    """Scrapes Ooni retailer locations from the Locally store-locator JSON endpoint."""

    headers = {
        "authority": "ooni-pizza-ovens.locally.com",
        "accept": "application/json, text/javascript, */*; q=0.01",
        "accept-language": "en-US,en;q=0.9",
        "sec-ch-ua": '"Not/A)Brand";v="99", "Google Chrome";v="115", "Chromium";v="115"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        ),
        "x-requested-with": "XMLHttpRequest",
    }

    def __init__(
        self, input_csv="all_countries_lat_long.csv", output_file="de_ooni.xlsx"
    ):
        self.input_csv = input_csv
        self.output_file = output_file
        self.count = 0

    def read_input(self):
        with open(self.input_csv, "r", encoding="utf-8") as input_file:
            reader = csv.reader(input_file, delimiter=",")
            next(reader, None)  # Skip header row
            for row in reader:
                latitude1 = str(row[1]).strip()
                longitude1 = str(row[2]).strip()
                latitude2 = str(row[3]).strip()
                longitude2 = str(row[4]).strip()
                latitude3 = str(row[5]).strip()
                longitude3 = str(row[6]).strip()
                url = (
                    "https://ooni-pizza-ovens.locally.com/stores/conversion_data"
                    "?has_data=true&company_id=186540&store_mode=&style=&color=&upc="
                    "&category=&inline=1&show_links_in_list=&parent_domain="
                    "&map_ne_lat={}&map_ne_lng={}&map_sw_lat={}&map_sw_lng={}"
                    "&map_center_lat={}&map_center_lng={}&map_distance_diag=3000"
                    "&sort_by=proximity&no_variants=0&only_retailer_id="
                    "&dealers_company_id=186540&only_store_id=false"
                    "&uses_alt_coords=false&q=false&zoom_level=4&lang=de-DE"
                ).format(
                    latitude1,
                    longitude1,
                    latitude2,
                    longitude2,
                    latitude3,
                    longitude3,
                )
                print("Querying URL:", url)
                self.target_url(url)

    def target_url(self, url):
        time.sleep(5)
        response = requests.get(url, headers=self.headers, timeout=30)
        response.raise_for_status()
        self.parsing_excel(response.text)

    def parsing_excel(self, resp):
        data = json.loads(resp)
        for marker in data.get("markers", []):
            marker_id = marker.get("id")
            name = marker.get("name")
            lat = marker.get("lat")
            lng = marker.get("lng")
            address = marker.get("address")
            city = marker.get("city")
            state = marker.get("state")
            zip_code = marker.get("zip")
            phone = marker.get("phone")
            country = marker.get("country")
            company_id = marker.get("company_id")
            is_temporarily_closed = bool(marker.get("is_temporarily_closed"))
            vendor_id = marker.get("vendor_id")

            print(
                f"\nid: {marker_id}\nname: {name}\nLatitude: {lat}\nLongitude: {lng}\n"
                f"Address: {address}\nCity: {city}\nState: {state}\nZip: {zip_code}\n"
                f"Phone: {phone}\nCountry: {country}\ncompany_id: {company_id}\n"
                f"is_temporarily_closed: {is_temporarily_closed}\nvendor_id: {vendor_id}"
            )

            if self.count == 0:
                workbook = openpyxl.Workbook()
                sheet = workbook.active
                sheet.append(
                    [
                        "id",
                        "name",
                        "Latitude",
                        "Longitude",
                        "Address",
                        "City",
                        "State",
                        "Zip",
                        "Phone",
                        "Country",
                        "Company ID",
                        "is_temporarily_closed",
                        "vendor_id",
                    ]
                )
            else:
                workbook = openpyxl.load_workbook(self.output_file)
                sheet = workbook.active

            sheet.append(
                [
                    marker_id,
                    name,
                    lat,
                    lng,
                    address,
                    city,
                    state,
                    zip_code,
                    phone,
                    country,
                    company_id,
                    is_temporarily_closed,
                    vendor_id,
                ]
            )
            self.count += 1
            workbook.save(self.output_file)
            print("Data saved in Excel:", self.count)


if __name__ == "__main__":
    scraper = OoniDealerScraper()
    scraper.read_input()
