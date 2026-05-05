import os
import json
import pandas as pd

from evaluations.val1_category import validate_category_batch
from evaluations.val3_comet     import validate_comet_batch

TRANSLATIONS_DIR = "outputs/translations"
OUTPUT_DIR       = "outputs/eval"
os.makedirs(OUTPUT_DIR, exist_ok=True)

LANG_FILES = {
    "Tamil": "Tamil_translations.json",
    "Telugu":  "Telugu_translations.json",
    "Kannada": "Kannada_translations.json",
    "Marathi": "Marathi_translations.json",
    "Bengali": "Bengali_translations.json",

}

LENGTH_RATIO_MIN = 0.5
LENGTH_RATIO_MAX = 3.0


# ── Val2 replacement: instant length/token ratio (no model) ──────────────────
def validate_length_batch(records: list[dict]) -> list[dict]:
    results = []
    for r in records:
        ratio = len(r["translated"]) / max(len(r["source_text"]), 1)
        results.append({
            "length_ratio": round(ratio, 3),
            "passed":       LENGTH_RATIO_MIN <= ratio <= LENGTH_RATIO_MAX,
        })
    return results


# ── Loader ────────────────────────────────────────────────────────────────────
def load_translations(lang_name: str) -> list[dict]:
    path = os.path.join(TRANSLATIONS_DIR, LANG_FILES[lang_name])
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    valid = [r for r in data if not r.get("failed", False)]
    print(f"  [{lang_name}] {len(valid)}/{len(data)} valid translations loaded")
    return valid


# ── Per-language eval ─────────────────────────────────────────────────────────
def evaluate_language(lang_name: str, records: list[dict]) -> list[dict]:
    out_file = os.path.join(OUTPUT_DIR, f"{lang_name}_eval.json")

    if os.path.exists(out_file):
        print(f"  [SKIP] {lang_name} already done → {out_file}")
        with open(out_file, "r", encoding="utf-8") as f:
            return json.load(f)

    print(f"  [{lang_name}] Val1 — zero-shot category batch...")
    val1 = validate_category_batch(records)

    print(f"  [{lang_name}] Val2 — length ratio (instant)...")
    val2 = validate_length_batch(records)

    print(f"  [{lang_name}] Val3 — COMET batch ({len(records)} samples)...")
    val3 = validate_comet_batch(records)

    results = [
        {
            "id":          rec["id"],
            "language":    lang_name,
            "label":       rec["label"],
            "source_text": rec["source_text"],
            "translated":  rec["translated"],
            "val1": val1[i],
            "val2": val2[i],
            "val3": val3[i],
        }
        for i, rec in enumerate(records)
    ]

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"  ✅ {lang_name} saved → {out_file}\n")
    return results


# ── Summary ───────────────────────────────────────────────────────────────────
def summarize(all_results: dict):
    rows = []
    for lang, records in all_results.items():
        for r in records:
            rows.append({
                "Language":       lang,
                "Label":          r["label"],
                "Category Match": int(r["val1"]["category_match"]),
                "Orig Category":  r["val1"]["original_category"],
                "Pred Category":  r["val1"]["predicted_category"],
                "Length Ratio":   r["val2"]["length_ratio"],
                "Length Passed":  int(r["val2"]["passed"]),
                "COMET Score":    r["val3"]["comet_score"],
                "COMET Passed":   int(r["val3"]["passed"]),
            })

    df = pd.DataFrame(rows)
    summary = df.groupby("Language").agg(
        Cat_Acc      = ("Category Match", "mean"),
        Length_Avg   = ("Length Ratio",   "mean"),
        Length_Pass  = ("Length Passed",  "mean"),
        COMET_Avg    = ("COMET Score",    "mean"),
        COMET_Pass   = ("COMET Passed",   "mean"),
        Total        = ("Category Match", "count"),
    ).round(3)

    summary["Cat_Acc"]     = (summary["Cat_Acc"]     * 100).round(1)
    summary["Length_Pass"] = (summary["Length_Pass"] * 100).round(1)
    summary["COMET_Pass"]  = (summary["COMET_Pass"]  * 100).round(1)

    summary.rename(columns={
        "Cat_Acc":     "Cat Acc (%)",
        "Length_Avg":  "Len Ratio Avg",
        "Length_Pass": "Len Pass (%)",
        "COMET_Avg":   "COMET Avg",
        "COMET_Pass":  "COMET Pass (%)",
    }, inplace=True)

    return df, summary


# ── Entry point ───────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("Evaluation: English → Regional (Val1 + Val2 + Val3 batched)")
    print("=" * 60)

    all_results = {}
    for lang_name in LANG_FILES:
        print(f"\n[{lang_name}]")
        records = load_translations(lang_name)
        all_results[lang_name] = evaluate_language(lang_name, records)

    full_df, summary = summarize(all_results)
    full_df.to_csv(os.path.join(OUTPUT_DIR, "eval_full.csv"),    index=False)
    summary.to_csv(os.path.join(OUTPUT_DIR, "eval_summary.csv"))

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(summary.to_string())
    print(f"\nSaved → {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()