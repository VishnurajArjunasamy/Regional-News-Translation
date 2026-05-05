import pandas as pd
import os

# Base path — update this to your local path
BASE_PATH = "../indic-nlp/L3Cube-IndicNews"

# Language folders and their codes
LANGUAGES = {
    "English": "English",
    "Tamil":   "Tamil",
    "Telugu":  "Telugu",
    "Marathi": "Marathi",
    "Bengali": "Bengali",
    "Kannada": 'Kannada'
}

# Dataset splits
# SPLITS = ["SHC", "LPC", "LDC"]
SPLITS = [ "LPC"]


# File naming pattern: {Lang}_{SPLIT}_Test.csv
def get_filepath(lang: str, split: str) -> str:
    print(f"{lang}_{split}_Test.csv")
    return os.path.join(BASE_PATH, lang, split, f"{lang}_{split}_Test.csv")

def extract_categories(lang: str, split: str) -> list[str]:
    filepath = get_filepath(lang, split)
    try:
        df = pd.read_csv(filepath)
        if "labels" in df.columns:
            categories = sorted(df["labels"].dropna().unique().tolist())
            return categories
        else:
            print(f"  [WARNING] 'labels' column not found in {filepath}")
            print(f"  Available columns: {df.columns.tolist()}")
            return []
    except FileNotFoundError:
        print(f"  [NOT FOUND] {filepath}")
        return []
    except Exception as e:
        print(f"  [ERROR] {filepath} → {e}")
        return []

def main():
    all_categories = {}

    for lang_name, lang_folder in LANGUAGES.items():
        print(f"\n{'='*50}")
        print(f"Language: {lang_name}")
        print(f"{'='*50}")
        all_categories[lang_name] = {}

        for split in SPLITS:
            cats = extract_categories(lang_folder, split)
            all_categories[lang_name][split] = cats
            print(f"  {split} ({len(cats)} categories): {cats}")

    # Print final summary
    print(f"\n{'='*50}")
    print("SUMMARY — Unique categories per language (from LPC)")
    print(f"{'='*50}")
    for lang, splits in all_categories.items():
        lpc_cats = splits.get("LPC", [])
        print(f"\n{lang} ({len(lpc_cats)}): {lpc_cats}")

    return all_categories

if __name__ == "__main__":
    result = main()