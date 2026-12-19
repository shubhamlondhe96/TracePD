"""CLI script to generate TracePD synthetic training cohort and 3 demo borrowers."""

from __future__ import annotations

import json
from pathlib import Path

from tracepd.pd_model.synthetic_data import build_all_synthetic_assets


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    summary = build_all_synthetic_assets(repo_root)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
