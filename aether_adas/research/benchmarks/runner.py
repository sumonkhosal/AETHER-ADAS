"""
AETHER ADAS 2.0 — M16 Benchmark Execution, Profiling, Failure Accounting & JSON/CSV Output.

Features:
- Latency measurement via time.perf_counter_ns() (mean, p50, p95, p99, max ms).
- Memory utilization via tracemalloc peak MiB + OS RSS before/after/delta MiB.
- Strict failure, invalid-output, and skipped sample accounting (never silently dropped).
- Pre-registered threshold evaluation and Draft 2020-12 schema validation.
- Standardized deterministic JSON and CSV export retaining ALL passed, failed, invalid,
  and skipped experiment records.
"""

from __future__ import annotations

import csv
import json
import math
import time
import tracemalloc
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

import jsonschema
import numpy as np

from ..core.types import SCHEMA_VERSION, validate_finite_float, validate_non_bool_int, validate_nonempty_str
from .config import (
    EnvironmentSnapshot,
    EvidenceLevel,
    ExperimentConfig,
    capture_environment_snapshot,
    get_process_rss_mb,
)


class ExperimentStatus(str, Enum):
    PASSED = "PASSED"
    FAILED = "FAILED"
    INVALID = "INVALID"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"


class SampleOutcome(str, Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    INVALID_OUTPUT = "INVALID_OUTPUT"
    SKIPPED = "SKIPPED"


@dataclass(frozen=True)
class SampleAccounting:
    total_samples: int
    success_count: int
    failed_count: int
    invalid_count: int
    skipped_count: int
    valid_sample_coverage: float
    failure_rate: float

    def __post_init__(self) -> None:
        tot = validate_non_bool_int(self.total_samples, "total_samples", min_value=0)
        s = validate_non_bool_int(self.success_count, "success_count", min_value=0)
        f = validate_non_bool_int(self.failed_count, "failed_count", min_value=0)
        inv = validate_non_bool_int(self.invalid_count, "invalid_count", min_value=0)
        sk = validate_non_bool_int(self.skipped_count, "skipped_count", min_value=0)
        if s + f + inv + sk != tot:
            raise ValueError(f"Sample counts ({s}+{f}+{inv}+{sk}) must sum to total_samples ({tot})")
        validate_finite_float(self.valid_sample_coverage, "valid_sample_coverage", min_value=0.0, max_value=1.0)
        validate_finite_float(self.failure_rate, "failure_rate", min_value=0.0, max_value=1.0)

    @classmethod
    def from_outcomes(cls, outcomes: Sequence[SampleOutcome]) -> "SampleAccounting":
        tot = len(outcomes)
        s = sum(1 for o in outcomes if o == SampleOutcome.SUCCESS)
        f = sum(1 for o in outcomes if o == SampleOutcome.FAILED)
        inv = sum(1 for o in outcomes if o == SampleOutcome.INVALID_OUTPUT)
        sk = sum(1 for o in outcomes if o == SampleOutcome.SKIPPED)
        cov = float(s) / float(tot) if tot > 0 else 0.0
        fail_rate = float(f + inv) / float(tot) if tot > 0 else 0.0
        return cls(
            total_samples=tot,
            success_count=s,
            failed_count=f,
            invalid_count=inv,
            skipped_count=sk,
            valid_sample_coverage=cov,
            failure_rate=fail_rate,
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_samples": self.total_samples,
            "success_count": self.success_count,
            "failed_count": self.failed_count,
            "invalid_count": self.invalid_count,
            "skipped_count": self.skipped_count,
            "valid_sample_coverage": self.valid_sample_coverage,
            "failure_rate": self.failure_rate,
        }


@dataclass(frozen=True)
class LatencySummary:
    count: int
    mean_ms: float
    p50_ms: float
    p95_ms: float
    p99_ms: float
    max_ms: float

    @classmethod
    def from_durations_ns(cls, durations_ns: Sequence[int]) -> "LatencySummary":
        if not durations_ns:
            return cls(count=0, mean_ms=0.0, p50_ms=0.0, p95_ms=0.0, p99_ms=0.0, max_ms=0.0)
        ms = np.array([d / 1_000_000.0 for d in durations_ns], dtype=np.float64)
        return cls(
            count=int(ms.size),
            mean_ms=float(np.mean(ms)),
            p50_ms=float(np.percentile(ms, 50.0)),
            p95_ms=float(np.percentile(ms, 95.0)),
            p99_ms=float(np.percentile(ms, 99.0)),
            max_ms=float(np.max(ms)),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "count": self.count,
            "mean_ms": self.mean_ms,
            "p50_ms": self.p50_ms,
            "p95_ms": self.p95_ms,
            "p99_ms": self.p99_ms,
            "max_ms": self.max_ms,
        }


@dataclass(frozen=True)
class MemorySummary:
    tracemalloc_peak_mb: float
    rss_before_mb: Optional[float]
    rss_after_mb: Optional[float]
    rss_delta_mb: Optional[float]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tracemalloc_peak_mb": self.tracemalloc_peak_mb,
            "rss_before_mb": self.rss_before_mb,
            "rss_after_mb": self.rss_after_mb,
            "rss_delta_mb": self.rss_delta_mb,
        }


@dataclass(frozen=True)
class ThresholdCheck:
    metric_name: str
    observed: Optional[float]
    comparator: str
    threshold: float
    passed: bool

    def __post_init__(self) -> None:
        validate_nonempty_str(self.metric_name, "metric_name")
        if self.comparator not in ("<=", "<", ">=", ">", "=="):
            raise ValueError(f"Unsupported comparator={self.comparator!r}")
        validate_finite_float(self.threshold, "threshold")
        if self.observed is not None:
            validate_finite_float(self.observed, "observed")
        if type(self.passed) is not bool:
            raise TypeError("passed must be exact bool")

    @classmethod
    def evaluate(cls, metric_name: str, observed: Optional[float], comparator: str, threshold: float) -> "ThresholdCheck":
        th = validate_finite_float(threshold, "threshold")
        if observed is None or not isinstance(observed, (int, float, np.integer, np.floating)) or isinstance(observed, bool):
            return cls(metric_name=metric_name, observed=None, comparator=comparator, threshold=th, passed=False)
        obs = float(observed)
        if not math.isfinite(obs):
            return cls(metric_name=metric_name, observed=None, comparator=comparator, threshold=th, passed=False)
        if comparator == "<=":
            ok = obs <= th
        elif comparator == "<":
            ok = obs < th
        elif comparator == ">=":
            ok = obs >= th
        elif comparator == ">":
            ok = obs > th
        elif comparator == "==":
            ok = obs == th
        else:
            raise ValueError(f"Unsupported comparator={comparator!r}")
        return cls(metric_name=metric_name, observed=obs, comparator=comparator, threshold=th, passed=bool(ok))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "metric_name": self.metric_name,
            "observed": self.observed,
            "comparator": self.comparator,
            "threshold": self.threshold,
            "passed": self.passed,
        }


@dataclass(frozen=True)
class BenchmarkResult:
    experiment_config: ExperimentConfig
    environment: EnvironmentSnapshot
    status: ExperimentStatus
    sample_accounting: SampleAccounting
    metrics: Mapping[str, Any]
    threshold_checks: Tuple[ThresholdCheck, ...]
    latency: LatencySummary
    memory: MemorySummary
    failure_reasons: Tuple[str, ...] = field(default_factory=tuple)
    warnings: Tuple[str, ...] = field(default_factory=tuple)
    schema_version: str = SCHEMA_VERSION

    @property
    def scientifically_validated_real_world(self) -> bool:
        return (
            self.experiment_config.evidence_level == EvidenceLevel.E2_REAL_DATASET_BENCHMARK
            and not self.experiment_config.gt_provenance.synthetic
            and self.status == ExperimentStatus.PASSED
        )

    def to_dict(self) -> Dict[str, Any]:
        clean_metrics: Dict[str, Any] = {}
        for k, v in self.metrics.items():
            if isinstance(v, (np.floating, float)):
                fv = float(v)
                clean_metrics[str(k)] = fv if math.isfinite(fv) else None
            elif isinstance(v, (np.integer, int)) and not isinstance(v, bool):
                clean_metrics[str(k)] = int(v)
            elif isinstance(v, (bool, str)) or v is None:
                clean_metrics[str(k)] = v
            else:
                clean_metrics[str(k)] = str(v)
        return {
            "schema_version": self.schema_version,
            "experiment_config": self.experiment_config.to_dict(),
            "environment": self.environment.to_dict(),
            "status": self.status.value,
            "evidence_level": self.experiment_config.evidence_level.value,
            "scientifically_validated_real_world": self.scientifically_validated_real_world,
            "sample_accounting": self.sample_accounting.to_dict(),
            "metrics": clean_metrics,
            "threshold_checks": [c.to_dict() for c in self.threshold_checks],
            "latency": self.latency.to_dict(),
            "memory": self.memory.to_dict(),
            "failure_reasons": list(self.failure_reasons),
            "warnings": list(self.warnings),
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, allow_nan=False, sort_keys=True)

    def to_flat_csv_row(self) -> Dict[str, Any]:
        d = self.to_dict()
        row: Dict[str, Any] = {
            "experiment_id": self.experiment_config.experiment_id,
            "module_id": self.experiment_config.module_id,
            "dataset_id": self.experiment_config.dataset_id,
            "sequence_id": self.experiment_config.sequence_id,
            "seed": self.experiment_config.seed,
            "config_hash": self.experiment_config.config_hash(),
            "status": self.status.value,
            "evidence_level": self.experiment_config.evidence_level.value,
            "scientifically_validated_real_world": self.scientifically_validated_real_world,
            "total_samples": self.sample_accounting.total_samples,
            "success_count": self.sample_accounting.success_count,
            "failed_count": self.sample_accounting.failed_count,
            "invalid_count": self.sample_accounting.invalid_count,
            "skipped_count": self.sample_accounting.skipped_count,
            "valid_sample_coverage": self.sample_accounting.valid_sample_coverage,
            "failure_rate": self.sample_accounting.failure_rate,
            "latency_mean_ms": self.latency.mean_ms,
            "latency_p95_ms": self.latency.p95_ms,
            "latency_max_ms": self.latency.max_ms,
            "tracemalloc_peak_mb": self.memory.tracemalloc_peak_mb,
            "rss_after_mb": self.memory.rss_after_mb,
            "failure_reasons": ";".join(self.failure_reasons),
        }
        for k, v in sorted(d["metrics"].items()):
            row[f"metric.{k}"] = v
        return row


def validate_benchmark_result_schema(result: BenchmarkResult, schema_path: Optional[Path] = None) -> None:
    """Validate serialized BenchmarkResult against benchmark_v1.schema.json (Draft 2020-12)."""
    if schema_path is None:
        schema_path = Path(__file__).resolve().parents[3] / "schemas" / "research" / "benchmark_v1.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(result.to_dict())


def export_benchmark_results(
    results: Sequence[BenchmarkResult],
    out_dir: Path,
    *,
    stem: str = "benchmark_results",
    validate_schema: bool = True,
) -> Tuple[Path, Path]:
    """
    Write ALL benchmark results (passed, failed, invalid, error, skipped) to both:
    - `<stem>.json` (full structured results + metadata)
    - `<stem>.csv` (flat tabular summary for statistical inspection)
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    if validate_schema:
        for res in results:
            validate_benchmark_result_schema(res)

    json_path = out_dir / f"{stem}.json"
    payload = {
        "schema_version": SCHEMA_VERSION,
        "total_experiments": len(results),
        "passed_experiments": sum(1 for r in results if r.status == ExperimentStatus.PASSED),
        "failed_experiments": sum(1 for r in results if r.status == ExperimentStatus.FAILED),
        "error_experiments": sum(1 for r in results if r.status in (ExperimentStatus.ERROR, ExperimentStatus.INVALID)),
        "skipped_experiments": sum(1 for r in results if r.status == ExperimentStatus.SKIPPED),
        "results": [r.to_dict() for r in results],
    }
    json_path.write_text(json.dumps(payload, indent=2, allow_nan=False, sort_keys=True), encoding="utf-8")

    csv_path = out_dir / f"{stem}.csv"
    rows = [r.to_flat_csv_row() for r in results]
    fieldnames: List[str] = []
    seen: set[str] = set()
    for row in rows:
        for k in row.keys():
            if k not in seen:
                seen.add(k)
                fieldnames.append(k)
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        if fieldnames:
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
    return json_path, csv_path


class BenchmarkRunner:
    """Deterministic experiment runner with latency/memory profiling and failure retention."""

    def __init__(self, *, lockfile_path: Optional[Path] = None, validate_schema: bool = True) -> None:
        self._env = capture_environment_snapshot(lockfile_path=lockfile_path)
        self._validate_schema = validate_schema

    @property
    def environment(self) -> EnvironmentSnapshot:
        return self._env

    def run_experiment(
        self,
        config: ExperimentConfig,
        fn: Callable[[ExperimentConfig, List[int]], Dict[str, Any]],
        *,
        threshold_specs: Sequence[Tuple[str, str, float]] = (),
    ) -> BenchmarkResult:
        """
        Execute `fn(config, sample_durations_ns)` under tracemalloc + RSS profiling.

        `fn` returns a dict containing:
        - `outcomes`: Sequence[SampleOutcome]
        - `metrics`: Mapping[str, Any]
        - optional `warnings`: Sequence[str]
        - optional `failure_reasons`: Sequence[str]

        Any unhandled exception is caught and retained as `ExperimentStatus.ERROR` rather
        than silently discarded.
        """
        sample_durations_ns: List[int] = []
        rss_before = get_process_rss_mb()
        was_tracing = tracemalloc.is_tracing()
        if not was_tracing:
            tracemalloc.start()
        else:
            tracemalloc.reset_peak()

        t0 = time.perf_counter_ns()
        try:
            raw = fn(config, sample_durations_ns)
            elapsed_ns = max(0, time.perf_counter_ns() - t0)
            if not sample_durations_ns:
                sample_durations_ns.append(elapsed_ns)
            outcomes = list(raw.get("outcomes", ()))
            metrics = dict(raw.get("metrics", {}))
            warnings = list(raw.get("warnings", ()))
            failure_reasons = list(raw.get("failure_reasons", ()))
            accounting = SampleAccounting.from_outcomes(outcomes)

            latency = LatencySummary.from_durations_ns(sample_durations_ns)
            metrics.setdefault("runtime_mean_ms", latency.mean_ms)
            metrics.setdefault("runtime_p95_ms", latency.p95_ms)
            metrics.setdefault("valid_sample_coverage", accounting.valid_sample_coverage)
            metrics.setdefault("failure_rate", accounting.failure_rate)

            checks: List[ThresholdCheck] = []
            for metric_name, comp, thresh in threshold_specs:
                chk = ThresholdCheck.evaluate(metric_name, metrics.get(metric_name), comp, thresh)
                checks.append(chk)
                if not chk.passed:
                    failure_reasons.append(
                        f"threshold_failed:{metric_name}({chk.observed} {comp} {thresh})"
                    )

            status = ExperimentStatus.PASSED if all(c.passed for c in checks) else ExperimentStatus.FAILED
            if accounting.total_samples > 0 and accounting.skipped_count == accounting.total_samples:
                status = ExperimentStatus.SKIPPED
        except Exception as exc:
            elapsed_ns = max(0, time.perf_counter_ns() - t0)
            if not sample_durations_ns:
                sample_durations_ns.append(elapsed_ns)
            accounting = SampleAccounting.from_outcomes([SampleOutcome.FAILED])
            metrics = {}
            checks = []
            latency = LatencySummary.from_durations_ns(sample_durations_ns)
            warnings = []
            failure_reasons = [f"unhandled_exception:{type(exc).__name__}:{exc}"]
            status = ExperimentStatus.ERROR

        _, peak_bytes = tracemalloc.get_traced_memory()
        if not was_tracing:
            tracemalloc.stop()
        rss_after = get_process_rss_mb()
        rss_delta = (rss_after - rss_before) if (rss_before is not None and rss_after is not None) else None
        memory = MemorySummary(
            tracemalloc_peak_mb=float(peak_bytes) / (1024.0 * 1024.0),
            rss_before_mb=rss_before,
            rss_after_mb=rss_after,
            rss_delta_mb=rss_delta,
        )

        result = BenchmarkResult(
            experiment_config=config,
            environment=self._env,
            status=status,
            sample_accounting=accounting,
            metrics=metrics,
            threshold_checks=tuple(checks),
            latency=latency,
            memory=memory,
            failure_reasons=tuple(failure_reasons),
            warnings=tuple(warnings),
        )
        if self._validate_schema:
            validate_benchmark_result_schema(result)
        return result
