import re
import openpyxl
import requests


class OoniWebsiteEnricher:
    """Enriches Ooni retailer Excel records with store website URLs from Locally."""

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

    def __init__(self, source_file="input.xlsx", output_file="output.xlsx"):
        self.source_file = source_file
        self.output_file = output_file

    def read_input(self):
        source_workbook = openpyxl.load_workbook(self.source_file)
        source_sheet = source_workbook.active

        output_workbook = openpyxl.Workbook()
        output_sheet = output_workbook.active
        output_sheet.append(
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
                "Email",
                "Website",
            ]
        )

        for row in source_sheet.iter_rows(min_row=2, values_only=True):
            (
                store_id,
                name,
                latitude,
                longitude,
                address,
                city,
                state,
                zip_code,
                phone,
                country,
                company_id,
                is_temporarily_closed,
                vendor_id,
                email,
            ) = row

            url = (
                "https://ooni-pizza-ovens.locally.com/conversion/location/store/{}"
                "?company_id=186540&only_retailer_id=&service=store-locator"
            ).format(store_id)
            print(url)
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            website = self.parsing_excel(response.content)

            output_sheet.append(
                [
                    store_id,
                    name,
                    latitude,
                    longitude,
                    address,
                    city,
                    state,
                    zip_code,
                    phone,
                    country,
                    company_id,
                    is_temporarily_closed,
                    vendor_id,
                    email,
                    website,
                ]
            )

        output_workbook.save(self.output_file)

    def parsing_excel(self, resp):
        data = str(resp)
        url_pattern = r'<br><a target=\\\\"_blank\\\\" href=\\\\"([^"]+)'
        matches = re.search(url_pattern, data)

        if matches:
            url_element = str(matches.group(1)).replace("\\", "").strip()
        else:
            url_element = "Nothing found"

        print(f"\nurl: {url_element}\n")
        return url_element


if __name__ == "__main__":
    scraper = OoniWebsiteEnricher()
    scraper.read_input()
