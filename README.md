# Dealer Locator Scrapers

A collection of Python web scrapers built to extract international dealer, distributor, and retail store-locator directories across outdoor, sporting, and consumer hardware brands.

> **Archived Portfolio Project:** Target websites, JSON feeds, Salesforce Demandware store-locator APIs, and DOM selectors may have changed since these scrapers were originally developed.

## Features & Scrapers Included

| Brand / Utility | Technique | Output |
| --- | --- | --- |
| **A-TEC** (`atecno/`) | REST CMS JSON feed + regex address parsing | CSV & Excel (`.xlsx`) |
| **Campingaz** (`campingaz/`) | Parameterized Selenium scraper across 10 European Demandware markets (BE, CZ, DK, ES, FR, IT, NL, PT, CH, UK) | Per-country Excel (`.xlsx`) |
| **Desert Tech** (`deserttech/`) | Public JSON endpoints for dealers & shooting ranges | CSV |
| **Ooni** (`ooni/`) | Locally API geo-bounding-box scraping + coordinate prep + website URL enrichment | CSV & Excel (`.xlsx`) |
| **DDupleks** (`dupleks/`) | Selenium + Scrapy Selector automation on Google My Maps viewer | Excel (`.xlsx`) |
| **Lapua** (`lapua/`) | HTTP HTML scraping + Scrapy XPath + email/address extraction | CSV |
| **LatLong** (`latlong/`) | Helper scraper collecting representative country lat/lng seed coordinates | CSV |
| **Max Fuchs** (`max_fuchs/`) | AJAX JSON-RPC POST queries across 24 European ISO country codes | Excel (`.xlsx`) |
| **MyLabRadar** (`mylabradar/`) | WordPress `admin-ajax.php` `store_search` geo-query scraper | Excel (`.xlsx`) |

## Project Structure

```text
dealer-locator-scrapers/
├── atecno/
│   ├── atecno_csv.py
│   └── atecno_excel.py
├── campingaz/
│   └── campingaz_scraper.py
├── deserttech/
│   └── deserttech.py
├── dupleks/
│   └── dupleks.py
├── lapua/
│   └── lapua.py
├── latlong/
│   └── latlong.py
├── max_fuchs/
│   └── max_fuchs_de.py
├── mylabradar/
│   └── mylabradar_excel.py
├── ooni/
│   ├── csv_set_up.py
│   ├── de_ooni.py
│   └── website_de_ooni.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Tech Stack

- **Python 3.9+**
- **Requests** – HTTP/JSON API and AJAX requests
- **Selenium** – Browser automation for dynamic store-locator endpoints & embedded maps
- **Scrapy (`scrapy.selector.Selector`)** – Fast XPath HTML parsing
- **OpenPyXL & CSV** – Structured spreadsheet and CSV export

## Setup & Usage

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Run any individual scraper from its directory or repo root. Examples:

   ```bash
   # Campingaz (single market or all 10 markets)
   python campingaz/campingaz_scraper.py --country uk
   python campingaz/campingaz_scraper.py --country all --headless

   # A-TEC dealers to Excel
   python atecno/atecno_excel.py

   # Max Fuchs B2B European dealers
   python max_fuchs/max_fuchs_de.py

   # Coordinate-driven workflow (LatLong -> Ooni / MyLabRadar)
   python latlong/latlong.py
   python ooni/csv_set_up.py
   python ooni/de_ooni.py
   ```

## Disclaimer

This repository is provided strictly for educational and portfolio demonstration purposes. Always review and respect target websites' `robots.txt`, terms of service, and applicable data regulations before scraping.
