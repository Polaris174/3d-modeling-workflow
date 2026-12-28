"""Optional local catalog shortlist; never loads model files or certifies fitness."""
import argparse
import json
import math
from pathlib import Path


def rank(catalog, budget, categories, exclude=()):
    if budget <= 0 or not categories:
        raise ValueError("positive budget and explicit compatible categories required")
    result = []
    for asset in catalog["assets"]:
        title = asset.get("title")
        if not title or title in exclude or asset.get("category") not in categories:
            continue
        count = asset.get("evaluated_viewport_triangles")
        source = "evaluated_viewport_triangles"
        if type(count) is not int or count <= 0:
            continue  # Unmeasured, multi-asset or raw-only counts need manual inspection.
        ratio = count / budget
        result.append({
            "title": title, "category": asset["category"],
            "triangles": count, "count_source": source, "ratio": round(ratio, 4),
            "band": "near_budget" if 0.5 <= ratio <= 1.5 else "outside_band",
            "manifest": asset.get("manifest"),
        })
    return sorted(result, key=lambda a: (
        a["band"] != "near_budget",
        abs(math.log2(a["triangles"] / budget)), a["title"],
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--budget", type=int, required=True)
    parser.add_argument("--category", action="append", required=True,
                        help="Exact compatible category from the catalog; repeat if needed.")
    parser.add_argument("--exclude", action="append", default=[],
                        help="Exact title(s) of known disallowed assets; not automatic detection.")
    args = parser.parse_args()
    if args.budget < 1:
        parser.error("--budget must be positive")
    data = json.loads(args.catalog.read_text(encoding="utf-8-sig"))
    print(json.dumps({
        "budget": args.budget,
        "scope": "Catalog viewport/evaluated-count shortlist only, not export budget, license, visual study or fitness proof.",
        "shortlist": rank(data, args.budget, args.category, args.exclude),
    }, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
