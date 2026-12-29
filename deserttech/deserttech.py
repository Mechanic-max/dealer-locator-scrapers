import csv
import json
import requests


class DesertTechScraper:
    """Scrapes Desert Tech dealer and range location JSON feeds into CSV files."""

    def __init__(self):
        self.dealer_count = 0
        self.range_count = 0

    def target_url(self, url):
        if "dealer_locations" in url:
            self.dealer_csv(url)
        elif "range_locations" in url:
            self.locator_csv(url)

    def locator_csv(self, url):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        records = json.loads(response.content.decode("ISO-8859-1"))

        for data in records:
            record_id = data.get("id")
            name = data.get("name")
            lat = data.get("lat")
            lng = data.get("lng")
            is_partner = data.get("isPartner")
            featured = data.get("featured")
            category = data.get("category")
            address = data.get("address")
            address2 = data.get("address2")
            city = data.get("city")
            state = data.get("state")
            postal = data.get("postal")
            phone = data.get("phone")
            web = data.get("web")
            hours1 = data.get("hours1")
            hours2 = data.get("hours2")
            hours3 = data.get("hours3")
            distance_min = data.get("distance_min")
            distance_max = data.get("distance_max")
            outdoor = data.get("outdoor")
            public = data.get("public")

            print(f"\nID: {record_id} | Name: {name} | City: {city}, {state}")

            with open(
                "range_locations.csv", "a", newline="", encoding="ISO-8859-1"
            ) as file:
                writer = csv.writer(file)
                if self.range_count == 0:
                    writer.writerow(
                        [
                            "ID",
                            "Name",
                            "Latitude",
                            "Longitude",
                            "isPartner",
                            "featured",
                            "category",
                            "Address",
                            "Address2",
                            "City",
                            "State",
                            "Postal",
                            "Phone",
                            "Website",
                            "Business hours1",
                            "Business hours2",
                            "Business hours3",
                            "distance_min",
                            "distance_max",
                            "outdoor",
                            "public",
                        ]
                    )
                writer.writerow(
                    [
                        record_id,
                        name,
                        lat,
                        lng,
                        is_partner,
                        featured,
                        category,
                        address,
                        address2,
                        city,
                        state,
                        postal,
                        phone,
                        web,
                        hours1,
                        hours2,
                        hours3,
                        distance_min,
                        distance_max,
                        outdoor,
                        public,
                    ]
                )
                self.range_count += 1
                print("Range records saved in CSV:", self.range_count)

    def dealer_csv(self, url):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        records = json.loads(response.content.decode("ISO-8859-1"))

        for item in records:
            record_id = item.get("id")
            name = item.get("name")
            lat = item.get("lat")
            lng = item.get("lng")
            address = item.get("address")
            address2 = item.get("address2")
            city = item.get("city")
            state = item.get("state")
            postal = item.get("postal")
            phone = item.get("phone")
            web = item.get("web")
            hours1 = item.get("hours1")
            hours2 = item.get("hours2")
            hours3 = item.get("hours3")

            print(f"\nID: {record_id} | Name: {name} | City: {city}, {state}")

            with open(
                "dealer_locations.csv", "a", newline="", encoding="ISO-8859-1"
            ) as file:
                writer = csv.writer(file)
                if self.dealer_count == 0:
                    writer.writerow(
                        [
                            "ID",
                            "Name",
                            "Latitude",
                            "Longitude",
                            "Address",
                            "Address2",
                            "City",
                            "State",
                            "Postal",
                            "Phone",
                            "Website",
                            "Business hours1",
                            "Business hours2",
                            "Business hours3",
                        ]
                    )
                writer.writerow(
                    [
                        record_id,
                        name,
                        lat,
                        lng,
                        address,
                        address2,
                        city,
                        state,
                        postal,
                        phone,
                        web,
                        hours1,
                        hours2,
                        hours3,
                    ]
                )
                self.dealer_count += 1
                print("Dealer records saved in CSV:", self.dealer_count)


if __name__ == "__main__":
    scraper = DesertTechScraper()
    urls = [
        "https://deserttech.com/data/dealer_locations.php",
        "https://deserttech.com/data/range_locations.php",
    ]
    for url in urls:
        scraper.target_url(url)
