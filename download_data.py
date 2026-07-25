"""
download_data.py

Downloads only the BBBC021 plates that contain MOA-labelled images.
Run from the project root directory.

Usage:
    python download_data.py
"""

import os
import urllib.request
import zipfile
import pandas as pd
from pathlib import Path
import ssl

# Bypass SSL certificate verification
ssl._create_default_https_context = ssl._create_unverified_context

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

BASE_URL = "https://data.broadinstitute.org/bbbc/BBBC021/"

METADATA_FILES = [
    "BBBC021_v1_image.csv",
    "BBBC021_v1_moa.csv",
    "BBBC021_v1_compound.csv",
]


def download_file(url, dest):
    """Download a file with progress."""
    if dest.exists():
        print(f"  Already exists: {dest.name}")
        return

    print(f"  Downloading {dest.name}...")
    urllib.request.urlretrieve(url, dest)
    print(f"  Done.")


def get_labelled_plates():
    """Read metadata and return list of plates with MOA labels."""
    images = pd.read_csv(DATA_DIR / "BBBC021_v1_image.csv")
    moa = pd.read_csv(DATA_DIR / "BBBC021_v1_moa.csv")

    merged = images.merge(
        moa,
        left_on=["Image_Metadata_Compound", "Image_Metadata_Concentration"],
        right_on=["compound", "concentration"],
        how="inner",
    )

    plates = sorted(merged["Image_Metadata_Plate_DAPI"].unique())
    return plates, merged


def plate_to_zip_name(plate):
    """Convert plate name like 'Week1_22123' to ZIP filename."""
    return f"BBBC021_v1_images_{plate}.zip"


def main():
    # Step 1: Download metadata
    print("Step 1: Downloading metadata files...")
    for f in METADATA_FILES:
        download_file(BASE_URL + f, DATA_DIR / f)

    # Step 2: Find plates with labelled images
    print("\nStep 2: Finding plates with MOA-labelled images...")
    plates, merged = get_labelled_plates()
    print(f"  Found {len(plates)} plates with labelled images:")
    for p in plates:
        n = len(merged[merged["Image_Metadata_Plate_DAPI"] == p])
        print(f"    {p}: {n} labelled images")

    # Step 3: Download plate ZIPs
    print(f"\nStep 3: Downloading {len(plates)} plate archives...")
    for plate in plates:
        zip_name = plate_to_zip_name(plate)
        zip_path = DATA_DIR / zip_name
        download_file(BASE_URL + zip_name, zip_path)

    # Step 4: Unzip
    print("\nStep 4: Extracting archives...")
    for plate in plates:
        zip_name = plate_to_zip_name(plate)
        zip_path = DATA_DIR / zip_name
        plate_dir = DATA_DIR / plate

        if plate_dir.exists():
            print(f"  Already extracted: {plate}")
            continue

        if not zip_path.exists():
            print(f"  ZIP not found: {zip_name}, skipping")
            continue

        print(f"  Extracting {zip_name}...")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(DATA_DIR)
        print(f"  Done.")

    # Step 5: Summary
    print("\nDone! Summary:")
    total_labelled = len(merged)
    total_size_gb = sum(
        (DATA_DIR / plate_to_zip_name(p)).stat().st_size
        for p in plates
        if (DATA_DIR / plate_to_zip_name(p)).exists()
    ) / 1e9
    print(f"  Plates downloaded: {len(plates)}")
    print(f"  Labelled images:   {total_labelled}")
    print(f"  Download size:     {total_size_gb:.1f} GB")
    print(f"\nYou can delete the .zip files to save space:")
    print(f"  rm data/BBBC021_v1_images_*.zip")


if __name__ == "__main__":
    main()
