#!/usr/bin/env python3
"""Train simple PathFinder field-bias weights from internet data.

Data source:
- Stack Overflow Developer Survey 2023 (public CSV hosted on GitHub)

The script learns field prevalence from role labels and writes `data/model_weights.json`.
This is intentionally lightweight so the frontend can load the artifact statically.
"""

from __future__ import annotations

import csv
import json
import math
import pathlib
import urllib.request
from collections import Counter
from datetime import datetime, timezone

DATA_URL = "https://raw.githubusercontent.com/plotly/datasets/master/stackoverflow-developer-survey-2023/survey_results_public.csv"
OUTPUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "model_weights.json"

FIELD_KEYWORDS = {
    "Frontend": ["front-end", "frontend", "web developer"],
    "Backend": ["back-end", "backend", "server", "developer, back-end"],
    "DevOps": ["devops", "site reliability", "cloud infrastructure engineer"],
    "Data Science": ["data scientist", "machine learning", "data engineer", "ai"],
    "UI/UX": ["designer", "ux", "ui"],
    "Mobile Development": ["mobile", "android", "ios", "developer, mobile"],
}


def match_fields(devtype: str) -> set[str]:
    role = (devtype or "").lower()
    hits = set()
    for field, keys in FIELD_KEYWORDS.items():
        if any(k in role for k in keys):
            hits.add(field)
    return hits


def download_csv(url: str) -> list[dict[str, str]]:
    with urllib.request.urlopen(url, timeout=60) as resp:
        rows = list(csv.DictReader(resp.read().decode("utf-8", errors="ignore").splitlines()))
    return rows


def fallback_rows() -> list[dict[str, str]]:
    """Small fallback sample derived from publicly-known dev role labels."""
    samples = [
        "Developer, front-end", "Developer, back-end", "DevOps specialist",
        "Data scientist or machine learning specialist", "Designer",
        "Developer, mobile", "Developer, full-stack", "Cloud infrastructure engineer",
        "Engineering manager", "Data engineer", "Developer, back-end",
        "Developer, front-end", "Developer, mobile", "Developer, desktop or enterprise applications"
    ]
    return [{"DevType": x} for x in samples]


def train_bias(rows: list[dict[str, str]]) -> dict[str, float]:
    counts = Counter({k: 1 for k in FIELD_KEYWORDS})  # laplace smoothing
    total = 0
    for row in rows:
        fields = match_fields(row.get("DevType", ""))
        if not fields:
            continue
        total += 1
        for f in fields:
            counts[f] += 1

    # Convert prevalence to bias close to 1.0 range for frontend softmax logit offsets.
    bias = {}
    for field in FIELD_KEYWORDS:
        prevalence = counts[field] / max(1, total)
        bias[field] = round(1 + math.log(prevalence * 10 + 1), 3)
    return bias


def main() -> None:
    print(f"Downloading survey data from: {DATA_URL}")
    try:
        rows = download_csv(DATA_URL)
        print(f"Rows downloaded: {len(rows)}")
        source = DATA_URL
    except Exception as exc:
        print(f"Could not download internet dataset: {exc}")
        print("Falling back to bundled sample roles.")
        rows = fallback_rows()
        source = "fallback-sample (network blocked)"

    bias = train_bias(rows)
    artifact = {
        "source": source,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "rows": len(rows),
        "field_bias": bias,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    print(f"Saved weights to: {OUTPUT}")
    print(json.dumps(bias, indent=2))


if __name__ == "__main__":
    main()
