import os
import json
import time
import pandas as pd
from translator import translate_article

BASE_PATH  = "../indic-nlp/L3Cube-IndicNews"
OUTPUT_DIR = "outputs/translations"
os.makedirs(OUTPUT_DIR, exist_ok=True)

LANGUAGES = {
    # "Telugu":  "Telugu",
    # "Bengali": "Bengali",
    "Tamil":"Tamil",
    "Kannada":"Kannada",
    "Marathi":"Marathi"
}

# ── Tier 1: 2000 RPM, no RPD cap ─────────────────────────────
N_SAMPLES     = 500
REQUEST_DELAY = 0.1      # 600 RPM effective — well under 2000 RPM
BATCH_SIZE    = 50
BATCH_PAUSE   = 1

# ── Retry config for 429 / server overload ───────────────────
MAX_RETRIES   = 5
RETRY_DELAYS  = [5, 10, 20, 40, 60]   # exponential backoff in seconds


def translate_with_retry(text: str, lang_name: str) -> tuple[str, bool]:
    """Translate with exponential backoff retry on failure."""
    for attempt in range(MAX_RETRIES):
        result = translate_article(text=text, target_lang=lang_name)

        # Success
        if not result.startswith("[Translation failed:"):
            return result, False

        # Check if it's a retryable error (429 / overload / quota)
        is_retryable = any(code in result for code in [
            "429", "503", "overloaded", "quota", "RESOURCE_EXHAUSTED",
            "too many requests", "rate limit"
        ])

        if is_retryable and attempt < MAX_RETRIES - 1:
            wait = RETRY_DELAYS[attempt]
            print(f"    ⚠️  Retryable error (attempt {attempt+1}/{MAX_RETRIES}), "
                  f"waiting {wait}s → {result[:60]}")
            time.sleep(wait)
        else:
            # Non-retryable or max retries exhausted
            print(f"    ❌ Failed after {attempt+1} attempts → {result[:80]}")
            return result, True

    return "[Translation failed: max retries exceeded]", True


def load_english_lpc(n: int = N_SAMPLES) -> pd.DataFrame:
    path = os.path.join(BASE_PATH, "English", "LPC", "English_LPC_Test.csv")
    df   = pd.read_csv(path)
    df.columns = [c.lower().strip() for c in df.columns]

    text_col  = next((c for c in df.columns if "text"  in c), df.columns[0])
    label_col = next((c for c in df.columns if "label" in c), df.columns[1])

    df = df[[text_col, label_col]].copy()
    df.columns = ["text", "label"]

    df = df.dropna(subset=["text", "label"])
    df = df[df["text"].str.strip().str.len() > 0]
    df = df[df["text"].apply(lambda x: len(str(x).split()) >= 5)]
    df = df.head(n).reset_index(drop=True)

    print(f"  Loaded {len(df)} valid English LPC samples")
    return df


def translate_to_language(lang_name: str, df: pd.DataFrame) -> list[dict]:
    out_file = os.path.join(OUTPUT_DIR, f"{lang_name}_translations.json")

    # Skip if fully done
    if os.path.exists(out_file):
        print(f"  [SKIP] {lang_name} already done → {out_file}")
        with open(out_file, "r", encoding="utf-8") as f:
            return json.load(f)

    # Resume mid-run from partial file
    partial_file = os.path.join(OUTPUT_DIR, f"{lang_name}_partial.json")
    if os.path.exists(partial_file):
        with open(partial_file, "r", encoding="utf-8") as f:
            results = json.load(f)
        start_idx = len(results)
        print(f"  [RESUME] {lang_name} from {start_idx}/{len(df)}")
    else:
        results   = []
        start_idx = 0

    for i, row in df.iloc[start_idx:].iterrows():
        translated, failed = translate_with_retry(row["text"], lang_name)

        results.append({
            "id":          int(i),
            "target_lang": lang_name,
            "label":       row["label"],
            "source_text": row["text"],
            "translated":  translated,
            "failed":      failed
        })

        elapsed_calls = len(results)
        eta_mins = round(((len(df) - elapsed_calls) * REQUEST_DELAY) / 60, 1)
        status   = "❌" if failed else "✅"
        print(f"  [{lang_name}] {elapsed_calls}/{len(df)} {status} "
              f"| {row['label']} | ETA ~{eta_mins}m")

        time.sleep(REQUEST_DELAY)

        # Save partial every batch
        if elapsed_calls % BATCH_SIZE == 0:
            with open(partial_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"  ── Batch {elapsed_calls//BATCH_SIZE} saved, "
                  f"pausing {BATCH_PAUSE}s...")
            time.sleep(BATCH_PAUSE)

    # Save final
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    if os.path.exists(partial_file):
        os.remove(partial_file)

    ok = sum(1 for r in results if not r["failed"])
    print(f"  ✅ {lang_name}: {ok}/{len(results)} → {out_file}\n")
    return results


def main():
    print("=" * 55)
    print("IndicNews English LPC → Regional (Gemini TIER 1)")
    print(f"Languages   : {list(LANGUAGES.keys())}")
    print(f"Samples     : {N_SAMPLES} per language")
    print(f"Total calls : {N_SAMPLES * len(LANGUAGES)}")
    print(f"Rate limit  : {REQUEST_DELAY}s/req ≈ 600 RPM (Tier 1: 2000 RPM)")
    est = round((N_SAMPLES * REQUEST_DELAY * len(LANGUAGES)) / 60, 1)
    print(f"Est. time   : ~{est} minutes (no retries)")
    print(f"Retry policy: up to {MAX_RETRIES} retries with backoff {RETRY_DELAYS}s")
    print("=" * 55)

    print("\nLoading English LPC...")
    en_df = load_english_lpc()

    all_results = {}
    for lang_name in LANGUAGES:
        print(f"\n[Target: {lang_name}]")
        all_results[lang_name] = translate_to_language(lang_name, en_df)

    combined = os.path.join(OUTPUT_DIR, "all_translations.json")
    with open(combined, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*55}")
    print("SUMMARY")
    print(f"{'='*55}")
    for lang, results in all_results.items():
        ok   = sum(1 for r in results if not r["failed"])
        fail = len(results) - ok
        print(f"  {lang:10} → ✅ {ok} ok  ❌ {fail} failed")
    print(f"\nAll saved → {combined}")


if __name__ == "__main__":
    main()