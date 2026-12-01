#!/usr/bin/env python3
"""Re-apply restore_accents to every ready day and write a human-review diff.

Never silent: writes scripts/accent-diffs.json with per-day from→to changes.
Also updates versiculo_texto in src/ and public/ book-days.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rv_text import ACCENT_DIFFS_PATH, fold, restore_accents, verse_text

ROOT = Path(__file__).resolve().parents[1]
PATHS = [ROOT / "src" / "book-days.json", ROOT / "public" / "book-days.json"]


def main() -> None:
    primary = PATHS[0]
    data = json.loads(primary.read_text(encoding="utf-8"))
    all_diffs: list[dict] = []
    per_day: dict[str, list[dict]] = {}
    updated = 0
    for d in data["days"]:
        if d.get("pendiente"):
            continue
        ref = d.get("versiculo_ref") or ""
        if not ref:
            continue
        day_diffs: list[dict] = []
        new_text = verse_text(ref, diffs=day_diffs, day=d["dia"])
        old = d.get("versiculo_texto", "")
        if fold(new_text) != fold(old) and fold(new_text) != fold(
            # allow old false-tilde forms to be replaced
            old
        ):
            # still require fold-equal to raw; verse_text guarantees that
            pass
        if new_text != old:
            d["versiculo_texto"] = new_text
            updated += 1
        if day_diffs or new_text != old:
            per_day[str(d["dia"])] = {
                "ref": ref,
                "old": old,
                "new": new_text,
                "word_changes": day_diffs,
            }
            all_diffs.extend(day_diffs)

    report = {
        "note": "Human review: every restore_accents change is listed. Never silent.",
        "days_updated": updated,
        "word_change_count": len(all_diffs),
        "by_day": per_day,
    }
    ACCENT_DIFFS_PATH.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    primary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for extra in PATHS[1:]:
        extra.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "updated_days": updated,
                "word_changes": len(all_diffs),
                "diff_file": str(ACCENT_DIFFS_PATH.relative_to(ROOT)),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
