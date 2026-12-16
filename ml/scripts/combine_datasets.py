
import pandas as pd
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_combined.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_cleaned.csv"
)


def extract_processor_features(processor):
    if pd.isna(processor):
        return pd.Series(["Unknown", "Unknown", None, None])

    value = str(processor).strip()
    lower = value.lower()

    # Processor manufacturer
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
        if family_match
        else "Unknown"
    )

    # Exact processor model
    model_match = re.search(
        r"\b(?:i[3579]-\d{4,5}[a-z]{0,3}|"
        r"\d{4,5}[a-z]{0,3})\b",
        lower
    )

    model = (
        model_match.group(0).upper()
        if model_match
        else None
    )

    # Extract only explicitly mentioned Intel generation.
    # Never interpret AMD Ryzen series as Intel generation.
    generation = None

    if manufacturer == "Intel":
        generation_match = re.search(
            r"\b(\d{1,2})(?:st|nd|rd|th)\s+gen\b",
            lower
        )

        if generation_match:
            generation = int(generation_match.group(1))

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

    # Extract screen size
    size_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:inch|inches|in\b)",
        value
    )

    display_size = (
        float(size_match.group(1))
        if size_match
        else None
    )

    # Only classify touchscreen when display information exists.
    touchscreen = "touch" in value

    return pd.Series([
        display_size,
        touchscreen
    ])


def main():

    # -----------------------------------------
    # 1. Load combined dataset
    # -----------------------------------------

    df = pd.read_csv(INPUT_FILE)

    print("Starting dataset cleaning...")
    print("Input records:", len(df))

    # -----------------------------------------
    # 2. Standardize brand names
    # -----------------------------------------

    brand_map = {
        "hp": "HP",
        "dell": "Dell",
        "lenovo": "Lenovo",
        "microsoft": "Microsoft",
        "sony": "Sony",
    }

    df["brand"] = (
        df["brand"]
        .astype("string")
        .str.strip()
        .str.lower()
        .map(brand_map)
        .fillna(df["brand"])
    )

    # -----------------------------------------
    # 3. Standardize laptop condition
    # -----------------------------------------

    condition_map = {
        "used": "used",
        "pre-owned": "pre_owned",
        "pre_owned": "pre_owned",
        "pre owned": "pre_owned",
        "refurbished": "refurbished",
    }

    df["condition"] = (
        df["condition"]
        .astype("string")
        .str.strip()
        .str.lower()
        .map(condition_map)
        .fillna("unknown")
    )

    # -----------------------------------------
    # 4. Convert numeric columns safely
    # -----------------------------------------

    numeric_columns = [
        "ram_gb",
        "storage_gb",
        "battery_health_percent",
        "warranty_months",
        "asking_price_bdt",
        "display_size_inches",
        "processor_generation",
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # -----------------------------------------
    # 5. Extract processor features
    # -----------------------------------------

    processor_features = df["processor"].apply(
        extract_processor_features
    )

    processor_features.columns = [
        "processor_manufacturer",
        "processor_family",
        "processor_model",
        "extracted_processor_generation",
    ]

    # Preserve source-provided generation values.
    # Fill missing values only with explicitly extracted values.
    if "processor_generation" in df.columns:
        df["processor_generation"] = (
            df["processor_generation"]
            .fillna(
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

    df = pd.concat(
        [
            df,
            processor_features[
                [
                    "processor_manufacturer",
                    "processor_family",
                    "processor_model",
                ]
            ],
        ],
        axis=1
    )

    # -----------------------------------------
    # 6. Extract display features
    # -----------------------------------------

    if "display" in df.columns:
        display_features = df["display"].apply(
            extract_display_features
        )
    else:
        display_features = pd.DataFrame(
            index=df.index,
            columns=[0, 1]
        )

    display_features.columns = [
        "extracted_display_size_inches",
        "display_touchscreen",
    ]

    # Preserve directly collected display sizes.
    # Use extracted values only when direct values are missing.
    if "display_size_inches" in df.columns:
        df["display_size_inches"] = (
            df["display_size_inches"]
            .fillna(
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

    # -----------------------------------------
    # 7. Preserve missing values
    # -----------------------------------------

    # Do not replace missing specifications with zero.
    # Do not guess processor generations.
    # Keep original source columns for traceability.

    # -----------------------------------------
    # 8. Validate dataset
    # -----------------------------------------

    duplicate_columns = df.columns[
        df.columns.duplicated()
    ].tolist()

    if duplicate_columns:
        raise ValueError(
            f"Duplicate columns detected: {duplicate_columns}"
        )

    if len(df) != 99:
        print(
            f"WARNING: Expected 99 records, "
            f"but found {len(df)}."
        )

    # -----------------------------------------
    # 9. Save cleaned dataset
    # -----------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    # -----------------------------------------
    # 10. Cleaning report
    # -----------------------------------------

    print("\nDATASET CLEANING COMPLETED")
    print("=" * 50)

    print("Total records:", len(df))
    print("Total columns:", len(df.columns))
    print("Output:", OUTPUT_FILE)

    print("\nBrand distribution:")
    print(df["brand"].value_counts(dropna=False))

    print("\nCondition distribution:")
    print(df["condition"].value_counts(dropna=False))

    print("\nProcessor manufacturer:")
    print(
        df["processor_manufacturer"]
        .value_counts(dropna=False)
    )

    print("\nProcessor family:")
    print(
        df["processor_family"]
        .value_counts(dropna=False)
    )

    print("\nProcessor generation:")
    print(
        df["processor_generation"]
        .value_counts(dropna=False)
    )

    print("\nDisplay size distribution:")
    print(
        df["display_size_inches"]
        .value_counts(dropna=False)
        .sort_index()
    )

    print("\nDisplay touchscreen:")
    print(
        df["display_touchscreen"]
        .value_counts(dropna=False)
    )

    print("\nMissing values in important columns:")

    important_columns = [
        "ram_gb",
        "gpu",
        "battery_health_percent",
        "warranty_months",
        "processor_generation",
        "display_size_inches",
        "display_touchscreen",
    ]

    available_columns = [
        column
        for column in important_columns
        if column in df.columns
    ]

    print(df[available_columns].isnull().sum())

    # Laptop Village verification
    print("\nLaptop Village verification:")

    laptop_village = df[
        df["source_name"] == "Laptop Village"
    ]

    print("Records:", len(laptop_village))

    print(
        laptop_village[
            [
                "brand",
                "model_name",
                "processor",
                "processor_generation",
                "display_size_inches",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
