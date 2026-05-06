import os
import json
import time
import argparse
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
# from translator import translate_article
from puter_translate import translate_article

BASE_PATH  = "../indic-nlp/L3Cube-IndicNews"
OUTPUT_DIR = "outputs/translations-ldc"
os.makedirs(OUTPUT_DIR, exist_ok=True)

LANGUAGES = {
    "Telugu":  "Telugu",
    "Bengali": "Bengali",
    "Tamil":   "Tamil",
    "Kannada": "Kannada",
    "Marathi": "Marathi"
}

DATASET_CONFIGS = {
    "SHC": {"file": "English_SHC_Test.csv", "subfolder": "SHC", "desc": "Short Headline Classification"},
    "LPC": {"file": "English_LPC_Test.csv", "subfolder": "LPC", "desc": "Long Paragraph Classification"},
    "LDC": {"file": "English_LDC_Test.csv", "subfolder": "LDC", "desc": "Long Document Classification"},
}

N_SAMPLES      = 500
BATCH_SIZE     = 50
BATCH_PAUSE    = 1
MAX_WORKERS    = 5
MAX_RETRIES    = 10
RETRY_DELAYS   = [5, 10, 20, 40, 60]


def translate_with_retry(text: str, lang_name: str) -> tuple[str, bool]:
    for attempt in range(MAX_RETRIES):
        result = translate_article(text=text, target_lang=lang_name)

        if not result.startswith("[Translation failed:"):
            return result, False

        is_retryable = any(code in result for code in [
            "429", "503", "overloaded", "quota", "RESOURCE_EXHAUSTED",
            "too many requests", "rate limit"
        ])

        if is_retryable and attempt < MAX_RETRIES - 1:
            wait = RETRY_DELAYS[attempt]
            print(f"    ⚠️  [{lang_name}] Retry {attempt+1}/{MAX_RETRIES} in {wait}s")
            time.sleep(wait)
        else:
            print(f"    ❌ [{lang_name}] Failed after {attempt+1} attempts")
            return result, True

    return "[Translation failed: max retries exceeded]", True


def load_english_dataset(dataset: str, n: int = N_SAMPLES) -> pd.DataFrame:
    cfg  = DATASET_CONFIGS[dataset]
    path = os.path.join(BASE_PATH, "English", cfg["subfolder"], cfg["file"])

    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset file not found: {path}")

    df = pd.read_csv(path)
    df.columns = [c.lower().strip() for c in df.columns]

    text_col  = next((c for c in df.columns if "text"  in c), df.columns[0])
    label_col = next((c for c in df.columns if "label" in c), df.columns[1])

    df = df[[text_col, label_col]].copy()
    df.columns = ["text", "label"]
    df = df.dropna(subset=["text", "label"])
    df = df[df["text"].str.strip().str.len() > 0]
    df = df[df["text"].apply(lambda x: len(str(x).split()) >= 5)]
    df = df.head(n).reset_index(drop=True)

    print(f"  Loaded {len(df)} valid English {dataset} samples")
    return df


def translate_to_language(lang_name: str, dataset: str,
                           df: pd.DataFrame,
                           max_workers: int = MAX_WORKERS) -> list[dict]:
    out_file     = os.path.join(OUTPUT_DIR, f"{lang_name}_{dataset}_translations.json")
    partial_file = os.path.join(OUTPUT_DIR, f"{lang_name}_{dataset}_partial.json")

    if os.path.exists(out_file):
        print(f"  [SKIP] {lang_name}/{dataset} → {out_file}")
        with open(out_file, "r", encoding="utf-8") as f:
            return json.load(f)

    # Resume from partial
    if os.path.exists(partial_file):
        with open(partial_file, "r", encoding="utf-8") as f:
            done = json.load(f)
        done_ids  = {r["id"] for r in done}
        results   = done
        start_idx = len(done)
        print(f"  [RESUME] {lang_name}/{dataset} from {start_idx}/{len(df)}")
    else:
        done_ids  = set()
        results   = []
        start_idx = 0

    remaining = df.iloc[start_idx:].copy()

    # ── Thread-safe state ─────────────────────────────────────
    lock          = Lock()
    completed_ctr = [start_idx]   # mutable counter in closure

    def _translate_row(row_tuple):
        i, row = row_tuple
        translated, failed = translate_with_retry(row["text"], lang_name)
        return {
            "id":          int(i),
            "target_lang": lang_name,
            "dataset":     dataset,
            "label":       row["label"],
            "source_text": row["text"],
            "translated":  translated,
            "failed":      failed,
        }

    # ── Concurrent execution ──────────────────────────────────
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_translate_row, (i, row)): i
            for i, row in remaining.iterrows()
        }

        for future in as_completed(futures):
            record = future.result()

            with lock:
                results.append(record)
                results.sort(key=lambda r: r["id"])   # keep order consistent
                completed_ctr[0] += 1
                count  = completed_ctr[0]
                status = "❌" if record["failed"] else "✅"
                eta    = round(((len(df) - count) / max_workers) * 0.1 / 60, 1)
                print(f"  [{lang_name}/{dataset}] {count}/{len(df)} {status} "
                      f"| {record['label']} | ETA ~{eta}m")

                # Save partial every BATCH_SIZE completions
                if count % BATCH_SIZE == 0:
                    with open(partial_file, "w", encoding="utf-8") as f:
                        json.dump(results, f, ensure_ascii=False, indent=2)
                    print(f"  ── Checkpoint {count//BATCH_SIZE} saved")

    # Save final
    results.sort(key=lambda r: r["id"])
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    if os.path.exists(partial_file):
        os.remove(partial_file)

    ok = sum(1 for r in results if not r["failed"])
    print(f"  ✅ {lang_name}/{dataset}: {ok}/{len(results)} → {out_file}\n")
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset",  choices=list(DATASET_CONFIGS.keys()), default="SHC")
    parser.add_argument("--samples",  type=int, default=N_SAMPLES)
    parser.add_argument("--langs",    nargs="+", choices=list(LANGUAGES.keys()),
                        default=list(LANGUAGES.keys()))
    parser.add_argument("--workers",  type=int, default=MAX_WORKERS,
                        help="Concurrent API calls per language (default: 10)")
    args = parser.parse_args()

    cfg = DATASET_CONFIGS[args.dataset]
    est = round((args.samples / args.workers * 0.1 * len(args.langs)) / 60, 1)

    print("=" * 55)
    print(f"IndicNews {args.dataset} → Regional (Gemini Tier 1)")
    print(f"Dataset     : {args.dataset} — {cfg['desc']}")
    print(f"Languages   : {args.langs}")
    print(f"Samples     : {args.samples} per language")
    print(f"Workers     : {args.workers} concurrent per language")
    print(f"Est. time   : ~{est} minutes")
    print("=" * 55)

    en_df = load_english_dataset(args.dataset, n=args.samples)

    all_results = {}
    for lang_name in args.langs:
        print(f"\n[Target: {lang_name}]")
        all_results[lang_name] = translate_to_language(
            lang_name, args.dataset, en_df, max_workers=args.workers
        )

    combined = os.path.join(OUTPUT_DIR, f"all_{args.dataset}_translations.json")
    with open(combined, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*55}\nSUMMARY — {args.dataset}\n{'='*55}")
    for lang, results in all_results.items():
        ok   = sum(1 for r in results if not r["failed"])
        fail = len(results) - ok
        print(f"  {lang:10} → ✅ {ok} ok  ❌ {fail} failed")
    print(f"\nAll saved → {combined}")


if __name__ == "__main__":
    main()