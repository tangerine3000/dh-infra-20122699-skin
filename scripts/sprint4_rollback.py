from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sprint4.registry import rollback_to_previous


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rollback active Sprint 4 model to previous promoted version.")
    parser.add_argument("--registry", default="artifacts/sprint4/model_registry.json")
    parser.add_argument(
        "--reason",
        default="Manual rollback after retrained model underperformed.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    previous = rollback_to_previous(args.registry, args.reason)
    print(f"Rolled back active model to: {previous}")


if __name__ == "__main__":
    main()

