"""
AETHER ADAS 2.0 — Phase 2 Unified Perception Benchmark CLI Runner (CPU-Only).

Executes M16-B benchmarks across M16, M07, M14, and M08 against pre-registered
thresholds in configs/research/m16_phase2_thresholds.json and exports standardized
JSON and CSV artifacts.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ACTIVE_ROOT = Path(__file__).resolve().parents[1]
if str(ACTIVE_ROOT) not in sys.path:
    sys.path.insert(0, str(ACTIVE_ROOT))

from aether_adas.research.benchmarks.perception_benchmarks import (
    DEFAULT_THRESHOLDS_PATH,
    run_phase2_benchmark_suite,
)
from aether_adas.research.benchmarks.runner import ExperimentStatus


def main() -> int:
    parser = argparse.ArgumentParser(description="Run AETHER ADAS 2.0 Phase 2 Unified Benchmarks (M16-B)")
    parser.add_argument("--thresholds", type=Path, default=DEFAULT_THRESHOLDS_PATH)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ACTIVE_ROOT.parent / "09_Validation_Results" / "phase2_benchmarks",
    )
    parser.add_argument("--stem", type=str, default="phase2_benchmarks")
    args = parser.parse_args()

    results, json_path, csv_path = run_phase2_benchmark_suite(
        thresholds_path=args.thresholds,
        out_dir=args.out_dir,
        stem=args.stem,
    )
    summary = {
        "total_experiments": len(results),
        "passed": sum(1 for r in results if r.status == ExperimentStatus.PASSED),
        "failed": sum(1 for r in results if r.status == ExperimentStatus.FAILED),
        "errors": sum(1 for r in results if r.status in (ExperimentStatus.ERROR, ExperimentStatus.INVALID)),
        "json_path": str(json_path),
        "csv_path": str(csv_path),
        "torch_loaded": "torch" in sys.modules,
        "experiments": [
            {
                "experiment_id": r.experiment_config.experiment_id,
                "module_id": r.experiment_config.module_id,
                "status": r.status.value,
                "latency_mean_ms": round(r.latency.mean_ms, 3),
                "latency_p95_ms": round(r.latency.p95_ms, 3),
                "tracemalloc_peak_mb": round(r.memory.tracemalloc_peak_mb, 3),
                "failure_reasons": list(r.failure_reasons),
            }
            for r in results
        ],
    }
    print(json.dumps(summary, indent=2))
    return 0 if summary["failed"] == 0 and summary["errors"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
