"""Download and extract the Zippto Night Owl v1.1 dataset into data/raw/."""

from pathlib import Path
import urllib.request
import zipfile

DATASET_URL = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
ZIP_PATH = RAW_DIR / "zippto_night_owl_v1.1.zip"


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if not ZIP_PATH.exists() or ZIP_PATH.stat().st_size == 0:
        print(f"Downloading dataset from {DATASET_URL} ...")
        urllib.request.urlretrieve(DATASET_URL, ZIP_PATH)
    print(f"Extracting {ZIP_PATH.name} to {RAW_DIR} ...")
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        zf.extractall(RAW_DIR)
    print("Done. Files in data/raw/:")
    for p in sorted(RAW_DIR.iterdir()):
        print(f"  - {p.name} ({p.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
