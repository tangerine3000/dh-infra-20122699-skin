from __future__ import annotations

import argparse
import csv
import json
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import sys

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sprint4.registry import load_registry


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run simple concurrent load tests against Sprint 4 API.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--duration-seconds", type=int, default=20)
    parser.add_argument("--users", default="1,5,10,20")
    parser.add_argument("--registry", default="artifacts/sprint4/model_registry.json")
    parser.add_argument("--output-dir", default="artifacts/sprint4/load_tests")
    return parser.parse_args()


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, int(round((p / 100.0) * (len(ordered) - 1)))))
    return float(ordered[idx])


def make_payload(registry_path: Path) -> dict[str, dict[str, float]]:
    registry = load_registry(registry_path)
    active = registry.get("active_version")
    if not active:
        raise RuntimeError("No active version in registry.")
    bundle_dir = Path(registry["models"][active]["bundle_dir"])
    metadata = json.loads((bundle_dir / "metadata.json").read_text(encoding="utf-8"))
    defaults = metadata["feature_contract"]["feature_defaults"]
    return {"features": defaults}


def run_single_level(base_url: str, duration: int, users: int, payload: dict[str, dict[str, float]]) -> dict[str, float]:
    stop_time = time.perf_counter() + duration
    latencies: list[float] = []
    lock = threading.Lock()
    total = 0
    errors = 0

    def worker() -> None:
        nonlocal total, errors
        while time.perf_counter() < stop_time:
            t0 = time.perf_counter()
            try:
                response = requests.post(f"{base_url}/predict", json=payload, timeout=5)
                ok = response.status_code == 200
            except requests.RequestException:
                ok = False
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            with lock:
                total += 1
                latencies.append(elapsed_ms)
                if not ok:
                    errors += 1

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=users) as pool:
        futures = [pool.submit(worker) for _ in range(users)]
        for fut in futures:
            fut.result()
    wall = max(1e-9, time.perf_counter() - start)

    return {
        "users": users,
        "duration_seconds": duration,
        "requests": total,
        "errors": errors,
        "error_rate": (errors / total) if total else 1.0,
        "throughput_rps": total / wall,
        "latency_avg_ms": statistics.mean(latencies) if latencies else 0.0,
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "latency_p99_ms": percentile(latencies, 99),
    }


def main() -> None:
    args = parse_args()
    users = [int(x.strip()) for x in args.users.split(",") if x.strip()]
    payload = make_payload(Path(args.registry))
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for level in users:
        metrics = run_single_level(args.base_url, args.duration_seconds, level, payload)
        results.append(metrics)
        print(
            f"users={level} rps={metrics['throughput_rps']:.2f} "
            f"p95={metrics['latency_p95_ms']:.2f}ms errors={metrics['errors']}"
        )

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_path = output_dir / f"load_test_{timestamp}.json"
    csv_path = output_dir / f"load_test_{timestamp}.csv"
    json_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    print(f"Saved results: {json_path}")
    print(f"Saved results: {csv_path}")


if __name__ == "__main__":
    main()

