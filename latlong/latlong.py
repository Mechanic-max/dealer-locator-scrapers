import csv
import re
import requests
from scrapy.selector import Selector


class LatLongScraper:
    """Scrapes country-level representative latitude/longitude coordinates from latlong.net."""

    def __init__(self, output_file="all_countries_lat_long.csv"):
        self.output_file = output_file
        self.count = 0

    def target_url(self, url):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        resp = Selector(text=response.text)
        total_countries = resp.xpath('//div[@class="row"]/following-sibling::ul/li/a')
        for country in total_countries:
            country_href = country.xpath(".//@href").extract_first()
            country_name = country.xpath(".//text()").extract_first()
            country_url = "https://www.latlong.net" + str(country_href)
            self.scraping_lat_long(country_url, country_name)

    def scraping_lat_long(self, url, country_name):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        resp = Selector(text=response.text)
        total_data = resp.xpath(
            "//h3[contains(text(),'Popular Places in')]/following-sibling::ul/li/text()"
        ).getall()
        for data in total_data:
            lat = None
            lng = None
            match = re.search(r"\(([^\,]+)\,\s*([^\)]+)", str(data))
            if match:
                lat = match.group(1)
                lng = match.group(2)

            print(f"Country: {country_name} | lat: {lat} | long: {lng}")

            with open(self.output_file, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                if self.count == 0:
                    writer.writerow(["Country", "lat", "long"])
                writer.writerow([country_name, lat, lng])
                self.count += 1
                print("Data saved in CSV:", self.count)


if __name__ == "__main__":
    scraper = LatLongScraper()
    urls = ["https://www.latlong.net/countries.html"]
    for url in urls:
        scraper.target_url(url)
