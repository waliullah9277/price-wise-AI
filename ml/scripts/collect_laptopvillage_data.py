
import json
import re
import time
from datetime import date
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "pricewise_laptopvillage_used_laptops.csv"
)

SOURCE_NAME = "Laptop Village"

CATEGORY_URL = (
    "https://laptopvillage.bd/products?condition=used"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)


# ============================================================
# TEXT UTILITIES
# ============================================================

def clean_text(value):
    if not value:
        return ""

    return re.sub(r"\s+", " ", str(value)).strip()


def get_page(url):
    response = SESSION.get(url, timeout=25)
    response.raise_for_status()

    return BeautifulSoup(response.text, "html.parser")


def normalize_brand(brand):
    if not brand:
        return None

    brand_mapping = {
        "hp": "HP",
        "dell": "Dell",
        "lenovo": "Lenovo",
        "microsoft": "Microsoft",
        "sony": "Sony",
        "asus": "Asus",
        "acer": "Acer",
        "apple": "Apple",
        "msi": "MSI",
    }

    normalized = brand.strip().lower()

    return brand_mapping.get( normalized, brand.strip())


def normalize_model_name(model_name):
    if not model_name:
        return None

    # Remove repeated words such as Dragonfly Dragonfly
    model_name = re.sub(
        r"\b(\w+)\s+\1\b",
        r"\1",
        model_name,
        flags=re.IGNORECASE,
    )

    return clean_text(model_name)


# ============================================================
# PRICE EXTRACTION
# ============================================================

def extract_price(text):
    match = re.search(
        r"(?:৳|Tk\.?|BDT)\s*([\d,]+)",
        text,
        re.IGNORECASE,
    )

    if not match:
        return None

    return int(match.group(1).replace(",", ""))


# ============================================================
# SPECIFICATION EXTRACTION
# ============================================================

def extract_number(pattern, text):
    match = re.search(
        pattern,
        text,
        re.IGNORECASE,
    )

    if not match:
        return None

    return float(match.group(1))



def extract_generation(processor):
    """
    Extract Intel CPU generation from processor name only.
    AMD processor generation remains None.
    """

    if not processor:
        return None

    # Only Intel processors are supported in this feature.
    if not re.search(r"\bIntel\b", processor, re.IGNORECASE):
        return None

    match = re.search(
        r"\b(\d{1,2})(?:st|nd|rd|th)\s*Gen\b",
        processor,
        re.IGNORECASE,
    )

    if match:
        return int(match.group(1))

    return None

def detect_brand(text):
    brands = [
        "HP",
        "Dell",
        "Lenovo",
        "Microsoft",
        "Sony",
        "Asus",
        "Acer",
        "Apple",
        "MSI",
    ]

    normalized = text.lower()

    for brand in brands:
        if re.search(
            rf"\b{re.escape(brand.lower())}\b",
            normalized,
        ):
            return brand

    return None


def extract_specs(text):

    # Processor extraction
    processor_match = re.search(
        r"((?:Intel\s+Core\s+[iI]\d|AMD\s+Ryzen)"
        r"[^,;]*?)"
        r"(?=\s+\d+\s*GB|\s+\d+\s*MHz|,|;|$)",
        text,
        re.IGNORECASE,
    )

    processor = (
        clean_text(processor_match.group(1))
        if processor_match
        else None
    )

    if processor:
        processor = re.sub(
            r"\s+RAM$",
            "",
            processor,
            flags=re.IGNORECASE,
        ).strip()

    # RAM extraction
    ram_gb = extract_number(
        r"(\d+)\s*GB\s*(?:DDR\d|LPDDR)",
        text,
    )

    # Storage extraction
    storage_gb = None

    storage_match = re.search(
        r"(\d+)\s*GB\s*(?:M\.2|NVMe|SATA|SSD)|"
        r"(\d+)\s*TB\s*(?:M\.2|NVMe|SATA|SSD)",
        text,
        re.IGNORECASE,
    )

    if storage_match:
        if storage_match.group(1):
            storage_gb = int(storage_match.group(1))

        elif storage_match.group(2):
            storage_gb = int(storage_match.group(2)) * 1024

    # Display size
    display_size = extract_number(
        r'(\d{1,2}(?:\.\d+)?)\s*(?:inch|")',
        text,
    )

    # Intel generation only
    processor_generation = extract_generation(processor)

    return {
        "processor": processor,
        "ram_gb": ram_gb,
        "storage_gb": storage_gb,
        "processor_generation": processor_generation,
        "display_size_inches": display_size,
    }


# ============================================================
# PRODUCT URL EXTRACTION
# ============================================================

def find_product_links(soup):
    links = set()

    for anchor in soup.find_all("a", href=True):

        href = anchor["href"]

        if "/product/" not in href:
            continue

        full_url = urljoin(
            CATEGORY_URL,
            href,
        ).split("#")[0]

        links.add(full_url)

    return sorted(links)


# ============================================================
# STRUCTURED DATA EXTRACTION
# ============================================================

def extract_json_ld(soup):
    products = []

    for script in soup.find_all(
        "script",
        type="application/ld+json",
    ):

        try:
            data = json.loads(
                script.string or script.get_text()
            )

            if isinstance(data, dict):
                products.append(data)

            elif isinstance(data, list):
                products.extend(data)

        except (json.JSONDecodeError, TypeError):
            continue

    return products


def get_product_json_ld(json_ld):

    for item in json_ld:

        item_type = item.get("@type")

        if isinstance(item_type, list):
            if "Product" in item_type:
                return item

        elif item_type == "Product":
            return item

    return {}


# ============================================================
# PRODUCT EXTRACTION
# ============================================================

def extract_product(url):

    soup = get_page(url)

    page_text = clean_text(
        soup.get_text(" ", strip=True)
    )

    # Product title
    title_tag = soup.find("h1")

    model_name = (
        clean_text(title_tag.get_text())
        if title_tag
        else None
    )

    if not model_name:
        return None

    model_name = normalize_model_name(model_name)

    # Structured data
    json_ld = extract_json_ld(soup)

    product_data = get_product_json_ld(json_ld)

    # Price extraction
    price = extract_price(page_text)

    offers = product_data.get("offers", {})

    if isinstance(offers, list) and offers:
        offers = offers[0]

    if isinstance(offers, dict):
        structured_price = offers.get("price")

        try:
            if structured_price is not None:
                price = int(float(structured_price))
        except (TypeError, ValueError):
            pass

    # Product specifications
    specs = extract_specs(page_text)

    # Brand extraction
    brand = detect_brand(model_name)

    brand_data = product_data.get("brand")

    if isinstance(brand_data, dict):
        brand = brand_data.get("name", brand)

    elif isinstance(brand_data, str):
        brand = brand_data

    brand = normalize_brand(brand)

    # Stock status
    if re.search(
        r"out of stock",
        page_text,
        re.IGNORECASE,
    ):
        stock_status = "out_of_stock"

    elif re.search(
        r"in stock",
        page_text,
        re.IGNORECASE,
    ):
        stock_status = "in_stock"

    else:
        stock_status = "unknown"

    return {
        "brand": brand,
        "model_name": model_name,
        "processor": specs["processor"],
        "ram_gb": specs["ram_gb"],
        "storage_gb": specs["storage_gb"],
        "gpu": None,
        "condition": "used",
        "battery_health_percent": None,
        "warranty_months": None,
        "asking_price_bdt": price,
        "source_name": SOURCE_NAME,
        "source_url": url,
        "collected_date": date.today().isoformat(),
        "display_size_inches": specs["display_size_inches"],
        "processor_generation": specs["processor_generation"],
        "stock_status": stock_status,
    }


# ============================================================
# MAIN DATA COLLECTION
# ============================================================

def main():

    print("\nPRICEWISE AI - LAPTOP VILLAGE DATA COLLECTOR")
    print("=" * 60)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nFetching used laptop listing page...")

    category_soup = get_page(CATEGORY_URL)

    product_urls = find_product_links(category_soup)

    print(
        "Unique product URLs found:",
        len(product_urls),
    )

    records = []

    for index, url in enumerate(
        product_urls,
        start=1,
    ):

        print(
            f"\n[{index}/{len(product_urls)}] Processing:"
        )

        print(url)

        try:

            record = extract_product(url)

            if not record:
                print("Skipped: product title not found.")
                continue

            if not record["asking_price_bdt"]:
                print("Skipped: price not found.")
                continue

            records.append(record)

            print("Model:", record["model_name"])
            print("Brand:", record["brand"])
            print("Price:", record["asking_price_bdt"])
            print("Processor:", record["processor"])
            print("RAM:", record["ram_gb"])
            print("Storage:", record["storage_gb"])
            print(
                "Display:",
                record["display_size_inches"],
            )

        except requests.RequestException as error:

            print("Request failed:", error)

        except Exception as error:

            print("Extraction failed:", error)

        # Respectful delay
        time.sleep(1.5)

    if not records:

        print("\nNo records collected.")
        return

    df = pd.DataFrame(records)

    # Remove duplicate product URLs
    df = df.drop_duplicates(
        subset=["source_url"],
        keep="first",
    )

    # Remove invalid prices
    df = df[
        df["asking_price_bdt"].notna()
        & (df["asking_price_bdt"] > 0)
    ].copy()

    # Save dataset
    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig",
    )

    print("\n" + "=" * 60)
    print("DATA COLLECTION COMPLETED")
    print("=" * 60)

    print("Total records:", len(df))
    print("Source:", SOURCE_NAME)
    print("Output:", OUTPUT_FILE)

    print("\nMissing values:")
    print(
        df.isnull().sum().to_string()
    )

    print("\nBrand distribution:")
    print(
        df["brand"].value_counts(dropna=False).to_string()
    )

    print("\nPrice distribution:")
    print(
        df["asking_price_bdt"].describe().to_string()
    )


if __name__ == "__main__":
    main()
