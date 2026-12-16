
import pandas as pd
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "bangladesh_used_laptops_combined.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "bangladesh_used_laptops_cleaned.csv"
)



def extract_processor_features(processor):

    if pd.isna(processor):
        return pd.Series(["Unknown", "Unknown", None, None])

    value = str(processor).strip()
    lower = value.lower()

    # Manufacturer
    if "intel" in lower:
        manufacturer = "Intel"
    elif "amd" in lower or "ryzen" in lower:
        manufacturer = "AMD"
    else:
        manufacturer = "Unknown"

    # Processor family
    family_match = re.search(
        r"(core\s+i[3579]|ryzen\s+[3579](?:\s+pro)?)",
        lower
    )

    family = (
        family_match.group(1).title()
        if family_match else "Unknown"
    )

    # Processor model
    # Supports Intel models such as:
    # i5-1145G7, i7-1165G7, i5-1035G1
    # Also supports AMD models such as:
    # 5650U, 6850U, 7525U

    model_match = re.search(
        r"\b(?:i[3579]-)?\d{4,5}[a-z]{0,3}\d?\b",
        lower
    )

    model = (
        model_match.group(0).upper()
        if model_match else None
    )

    # Explicit Intel generation only
    generation = None

    if manufacturer == "Intel":
        generation_match = re.search(
            r"\b(\d{1,2})(?:st|nd|rd|th)\s+gen\b",
            lower
        )

        if generation_match:
            generation = int(generation_match.group(1))

        elif model:
            # Derive generation only from a recognized Intel model.
            # 4-digit models: first digit is generation.
            # 5-digit models: first two digits are generation.
            model_number = re.search(r"\d+", model)

            if model_number:
                digits = model_number.group(0)

                if len(digits) == 4:
                    generation = int(digits[0])
                elif len(digits) == 5:
                    generation = int(digits[:2])

    return pd.Series([
        manufacturer,
        family,
        model,
        generation
    ])


def extract_display_features(display):

    if pd.isna(display):
        return pd.Series([None, None])

    value = str(display).strip().lower()

    size_match = re.search(
        r'(\d+(?:\.\d+)?)\s*(?:inches|inch|in\b|")',
        value
    )

    display_size = (
        float(size_match.group(1))
        if size_match else None
    )

    touchscreen = "touch" in value

    return pd.Series([
        display_size,
        touchscreen
    ])


def main():

    # 1. Load dataset
    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    df = pd.read_csv(INPUT_FILE)

    print("\nPRICEWISE AI - DATASET CLEANING")
    print("=" * 55)
    print("Input records:", len(df))

    # 2. Check duplicate input columns
    if df.columns.duplicated().any():
        raise ValueError(
            "Input dataset contains duplicate column names."
        )

    # 3. Standardize brands
    brand_map = {
        "hp": "HP",
        "dell": "Dell",
        "lenovo": "Lenovo",
        "microsoft": "Microsoft",
        "sony": "Sony"
    }

    original_brand = df["brand"].copy()

    df["brand"] = (
        df["brand"]
        .astype("string")
        .str.strip()
        .str.lower()
        .map(brand_map)
        .fillna(original_brand)
    )

    # 4. Standardize condition
    condition_map = {
        "used": "used",
        "pre-owned": "pre_owned",
        "pre_owned": "pre_owned",
        "pre owned": "pre_owned",
        "refurbished": "refurbished"
    }

    df["condition"] = (
        df["condition"]
        .astype("string")
        .str.strip()
        .str.lower()
        .map(condition_map)
        .fillna("unknown")
    )

    # 5. Convert numeric columns
    numeric_columns = [
        "ram_gb",
        "storage_gb",
        "battery_health_percent",
        "warranty_months",
        "asking_price_bdt",
        "display_size_inches",
        "processor_generation"
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # 6. Extract processor features
    processor_features = df["processor"].apply(
        extract_processor_features
    )

    processor_features.columns = [
        "processor_manufacturer",
        "processor_family",
        "processor_model",
        "extracted_processor_generation"
    ]

    # Preserve collected generation.
    # Fill only missing values using explicit extraction.
    if "processor_generation" in df.columns:
        df["processor_generation"] = (
            df["processor_generation"].fillna(
                processor_features[
                    "extracted_processor_generation"
                ]
            )
        )
    else:
        df["processor_generation"] = (
            processor_features[
                "extracted_processor_generation"
            ]
        )

    # Add only three new processor columns.
    df = pd.concat(
        [
            df,
            processor_features[
                [
                    "processor_manufacturer",
                    "processor_family",
                    "processor_model"
                ]
            ]
        ],
        axis=1
    )

    # 7. Extract display features
    display_features = df["display"].apply(
        extract_display_features
    )

    display_features.columns = [
        "extracted_display_size_inches",
        "display_touchscreen"
    ]

    # Preserve directly collected screen sizes.
    if "display_size_inches" in df.columns:
        df["display_size_inches"] = (
            df["display_size_inches"].fillna(
                display_features[
                    "extracted_display_size_inches"
                ]
            )
        )
    else:
        df["display_size_inches"] = (
            display_features[
                "extracted_display_size_inches"
            ]
        )

    df["display_touchscreen"] = (
        display_features["display_touchscreen"]
    )

    # 8. Validate
    if df.columns.duplicated().any():
        raise ValueError("Duplicate columns detected after cleaning.")

    if df["asking_price_bdt"].isna().any():
        raise ValueError("Missing asking prices detected.")

    # 9. Save
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    # 10. Report
    print("\nCLEANING COMPLETED")
    print("=" * 55)

    print("Records:", len(df))
    print("Columns:", len(df.columns))
    print("Duplicate columns:", 0)

    print("\nBrand distribution:")
    print(df["brand"].value_counts(dropna=False))

    print("\nCondition distribution:")
    print(df["condition"].value_counts(dropna=False))

    print("\nProcessor manufacturer:")
    print(df["processor_manufacturer"].value_counts(dropna=False))

    print("\nProcessor family:")
    print(df["processor_family"].value_counts(dropna=False))

    print("\nProcessor generation:")
    print(
        df["processor_generation"]
        .value_counts(dropna=False)
        .sort_index()
    )

    print("\nDisplay size:")
    print(
        df["display_size_inches"]
        .value_counts(dropna=False)
        .sort_index()
    )

    print("\nMissing values:")
    print(
        df[
            [
                "ram_gb",
                "gpu",
                "battery_health_percent",
                "warranty_months",
                "processor_generation",
                "display_size_inches",
                "display_touchscreen"
            ]
        ].isna().sum()
    )

    # 11. Laptop Village verification
    print("\nLaptop Village verification:")

    lv = df[df["source_name"] == "Laptop Village"]

    print("Records:", len(lv))

    print(
        lv[
            [
                "brand",
                "model_name",
                "processor_generation",
                "display_size_inches"
            ]
        ].to_string(index=False)
    )

    print("\nSaved:", OUTPUT_FILE)
    print("Cleaning pipeline finished successfully!")


if __name__ == "__main__":
    main()
