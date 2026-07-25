"""
cleanup_data.py

Deletes image files that don't have MOA labels.
Keeps metadata CSVs and labelled images only.

Run from the project root directory.

Usage:
    python cleanup_data.py          # preview what will be deleted
    python cleanup_data.py --delete  # actually delete
"""

import sys
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data")


def get_labelled_filenames():
    """Return set of all filenames that have MOA labels."""
    images = pd.read_csv(DATA_DIR / "BBBC021_v1_image.csv")
    moa = pd.read_csv(DATA_DIR / "BBBC021_v1_moa.csv")

    labelled = images.merge(
        moa,
        left_on=["Image_Metadata_Compound", "Image_Metadata_Concentration"],
        right_on=["compound", "concentration"],
        how="inner",
    )

    keep = set()
    for _, row in labelled.iterrows():
        keep.add(row["Image_FileName_DAPI"])
        keep.add(row["Image_FileName_Tubulin"])
        keep.add(row["Image_FileName_Actin"])

    return keep


def find_tif_files():
    """Find all .tif files in data/."""
    return list(DATA_DIR.rglob("*.tif")) + list(DATA_DIR.rglob("*.TIF"))


def main():
    delete = "--delete" in sys.argv

    print("Finding labelled images...")
    keep_filenames = get_labelled_filenames()
    print(f"  Labelled image files to keep: {len(keep_filenames)}")

    print("Scanning disk...")
    all_tifs = find_tif_files()
    print(f"  Total .tif files on disk: {len(all_tifs)}")

    to_delete = [f for f in all_tifs if f.name not in keep_filenames]
    to_keep = [f for f in all_tifs if f.name in keep_filenames]

    delete_size = sum(f.stat().st_size for f in to_delete) / 1e9
    keep_size = sum(f.stat().st_size for f in to_keep) / 1e9

    print(f"\n  Files to keep:   {len(to_keep)} ({keep_size:.1f} GB)")
    print(f"  Files to delete: {len(to_delete)} ({delete_size:.1f} GB)")

    if not delete:
        print(f"\nThis is a preview. Run with --delete to actually remove files:")
        print(f"  python cleanup_data.py --delete")
        return

    print(f"\nDeleting {len(to_delete)} files...")
    for f in to_delete:
        f.unlink()
    print("Done.")

    # Remove empty directories
    for d in sorted(DATA_DIR.rglob("*"), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
            print(f"  Removed empty directory: {d}")

    print(f"\nFreed {delete_size:.1f} GB.")


if __name__ == "__main__":
    main()
