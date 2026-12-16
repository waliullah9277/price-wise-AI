
import csv
from pathlib import Path

OUTPUT_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "pricewise_bangladesh_used_laptops_source2.csv"
)

COLUMNS = [
    "brand",
    "model_name",
    "processor",
    "ram_gb",
    "storage_gb",
    "gpu",
    "condition",
    "battery_health_percent",
    "warranty_months",
    "asking_price_bdt",
    "source_name",
    "source_url",
    "collected_date",
]

ROWS = [
    # Mega Buy BD
    ["Lenovo", "ThinkPad T490", "Intel Core i5 8th Gen", "", 256, "", "Used", "", "", 26000, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["HP", "ProBook 640 G5", "Intel Core i5 8th Gen", 8, 256, "", "Used", "", "", 27900, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["Lenovo", "ThinkPad T480s", "Intel Core i5 8th Gen", 8, 256, "", "Used", "", "", 29400, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["HP", "EliteBook 840 G5", "Intel Core i7 8th Gen", 8, 256, "", "Used", "", "", 34900, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["Microsoft", "Surface Laptop 3", "Intel Core i5 10th Gen", 8, 256, "", "Used", "", "", 35400, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["HP", "ProBook 450 G7", "Intel Core i5 10th Gen", 8, 256, "", "Used", "", "", 36900, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["HP", "ProBook 640 G8", "Intel Core i5 11th Gen", 8, 256, "", "Used", "", "", 36900, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["Lenovo", "ThinkPad X1 Carbon", "Intel Core i5 8th Gen", 8, 256, "", "Used", "", "", 36900, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["HP", "EliteBook 840 G6", "Intel Core i7 8th Gen", 8, 256, "", "Used", "", "", 37900, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],
    ["HP", "EliteBook 840 G7", "Intel Core i5 10th Gen", 8, 256, "", "Used", "", "", 37900, "Mega Buy BD", "https://www.megabuybd.com/monitor/used-laptop", "2026-12-16"],

    # Noakhali Tech
    ["Dell", "Latitude 5420", "Intel Core i5 11th Gen", 8, 256, "", "Refurbished", "", "", 34000, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["Lenovo", "ThinkPad T14", "Intel Core i5 10th Gen", 16, 256, "", "Refurbished", "", "", 35000, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["HP", "EliteBook 840 G8", "Intel Core i5 11th Gen", 8, 256, "", "Refurbished", "", "", 39500, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["HP", "EliteBook 840 G7", "Intel Core i5 10th Gen", 8, 256, "", "Refurbished", "", "", 37000, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["Dell", "Latitude 5320", "Intel Core i5 11th Gen", 16, 256, "", "Used", "", "", 34500, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["HP", "ProBook 440 G7", "Intel Core i5 10th Gen", 8, 256, "", "Used", "", "", 32500, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["Dell", "Latitude 5430", "Intel Core i5 12th Gen", 8, 256, "", "Used", "", "", 36800, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["Lenovo", "ThinkPad L14", "Intel Core i5 10th Gen", 8, 256, "", "Used", "", "", 32500, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["HP", "ZBook Firefly 14 G8", "Intel Core i7 11th Gen", 16, 512, "", "Used", "", "", 56500, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],
    ["Dell", "Latitude 5490", "Intel Core i5 8th Gen", 8, 256, "", "Used", "", "", 25500, "Noakhali Tech", "https://www.noakhalitech.com/used-laptop", "2026-12-16"],

    # Computer Village
    ["Dell", "Latitude 5400", "Intel Core i5-8365U 8th Gen", 8, 256, "", "Pre-owned", "", "", 27000, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["HP", "ProBook 640 G5", "Intel Core i5 8th Gen", 8, 256, "Shared 4GB graphics (listing description)", "Pre-owned", "", "", 28000, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["HP", "EliteBook 840 G5", "Intel Core i5-8250U 8th Gen", 8, 256, "", "Pre-owned", "", "", 28500, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["Dell", "Latitude 7490", "Intel Core i5-8250U 8th Gen", 8, 256, "", "Pre-owned", "", "", 29500, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["Dell", "Latitude E7470", "Intel Core i5 6th Gen", 8, 256, "", "Pre-owned", "", "", 29500, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["Lenovo", "ThinkPad T480s", "Intel Core i5-8260U 8th Gen", 8, 256, "", "Pre-owned", "", "", 29500, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["Dell", "Latitude 5410", "Intel Core i5-10210U 10th Gen", 8, 256, "", "Pre-owned", "", "", 30000, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["HP", "EliteBook 840 G6", "Intel Core i5-8365U 8th Gen", 8, 256, "Intel UHD Graphics 620", "Pre-owned", "", "", 30000, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["Dell", "Latitude 5410", "Intel Core i5-10210U 10th Gen", 16, 256, "", "Pre-owned", "", "", 35000, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["HP", "EliteBook 840 G5", "Intel Core i7-8650U 8th Gen", 8, 256, "", "Pre-owned", "", "", 35000, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
    ["Dell", "Latitude 5420", "Intel Core i5-1135G7 11th Gen", 8, 256, "", "Pre-owned", "", "", 36500, "Computer Village", "https://www.computervillage.com.bd/preownedlaptop", "2026-12-16"],
]


def main():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        writer.writerows(ROWS)

    print(f"Dataset created: {OUTPUT_FILE}")
    print(f"Total records: {len(ROWS)}")


if __name__ == "__main__":
    main()
