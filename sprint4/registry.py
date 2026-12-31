from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _default_registry() -> dict[str, Any]:
    return {"active_version": None, "models": {}, "promotion_history": []}


def load_registry(path: Path) -> dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return _default_registry()
    return json.loads(path.read_text(encoding="utf-8"))


def save_registry(path: Path, registry: dict[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(registry, indent=2), encoding="utf-8")


def register_model(
    registry_path: Path,
    *,
    version: str,
    bundle_dir: Path,
    summary_metrics: dict[str, float],
    note: str,
    parent_version: str | None,
) -> None:
    registry = load_registry(registry_path)
    registry["models"][version] = {
        "bundle_dir": str(bundle_dir),
        "summary_metrics": summary_metrics,
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "parent_version": parent_version,
        "note": note,
    }
    save_registry(registry_path, registry)


def promote_model(registry_path: Path, version: str, reason: str) -> None:
    registry = load_registry(registry_path)
    if version not in registry["models"]:
        raise ValueError(f"Cannot promote unknown version: {version}")
    prev = registry.get("active_version")
    registry["active_version"] = version
    registry["promotion_history"].append(
        {
            "from": prev,
            "to": version,
            "reason": reason,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
    )
    save_registry(registry_path, registry)


def rollback_to_previous(registry_path: Path, reason: str) -> str:
    registry = load_registry(registry_path)
    history = registry.get("promotion_history", [])
    if len(history) < 2:
        raise ValueError("Rollback requires at least one previous promoted version.")

    current = registry.get("active_version")
    previous = history[-2]["to"]
    if previous is None:
        raise ValueError("Previous active version is undefined; cannot rollback.")
    if previous not in registry["models"]:
        raise ValueError(f"Previous version not found in registry: {previous}")

    registry["active_version"] = previous
    registry["promotion_history"].append(
        {
            "from": current,
            "to": previous,
            "reason": reason,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "rollback": True,
        }
    )
    save_registry(registry_path, registry)
    return previous

