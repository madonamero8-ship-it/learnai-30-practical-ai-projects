"""Industrial Computer Vision Geometry, PPE Safety & Quality Control Engine.

Zero-dependency Python 3.10+ reference implementation for Learn AI Academy
(MIT #32 — learnai-30-practical-ai-projects).

Features:
- Exact Bounding-Box Intersection-over-Union (IoU).
- Class-aware and class-agnostic Non-Maximum Suppression (NMS).
- Ray-casting Point-in-Polygon danger-zone intrusion detection.
- Factory PPE compliance evaluator (helmet, safety vest, restricted zone).
- Industrial Defect QC calculator (Yield %, DPU, DPO, DPMO, Six Sigma level,
  Pareto defect ranking).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class BoundingBox:
    """Axis-aligned detection bounding box in pixel or normalized coordinates."""

    x1: float
    y1: float
    x2: float
    y2: float
    label: str
    confidence: float = 1.0

    def __post_init__(self) -> None:
        if self.x2 < self.x1 or self.y2 < self.y1:
            raise ValueError(
                f"Invalid bounding box coordinates: ({self.x1}, {self.y1}, {self.x2}, {self.y2})"
            )
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError(f"Confidence must be in [0, 1], got {self.confidence}")

    @property
    def width(self) -> float:
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        return self.y2 - self.y1

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def center(self) -> tuple[float, float]:
        return ((self.x1 + self.x2) / 2.0, (self.y1 + self.y2) / 2.0)

    @property
    def foot_point(self) -> tuple[float, float]:
        """Bottom-center ground contact point for floor-plane zone checks."""
        return ((self.x1 + self.x2) / 2.0, self.y2)


@dataclass(frozen=True)
class DangerZone:
    """Named polygonal restricted/forklift/machinery hazard zone."""

    zone_id: str
    name: str
    polygon: tuple[tuple[float, float], ...]


@dataclass(frozen=True)
class PpeViolation:
    """Single detected HSE/PPE violation on a monitored worker."""

    worker_index: int
    violation_type: str  # MISSING_HELMET | MISSING_VEST | DANGER_ZONE_INTRUSION
    severity: str  # HIGH | CRITICAL
    details: str
    worker_box: BoundingBox


@dataclass(frozen=True)
class PpeFrameReport:
    """Industrial HSE/PPE compliance summary for a single camera frame."""

    workers_detected: int
    compliant_workers: int
    compliance_rate_pct: float
    violations: tuple[PpeViolation, ...]
    filtered_detections_count: int
    iso_45001_status: str  # COMPLIANT | ACTION_REQUIRED | CRITICAL_STOP


@dataclass(frozen=True)
class QcMetricsReport:
    """Manufacturing Quality Control & Six Sigma DPMO metrics summary."""

    units_inspected: int
    defects_found: int
    opportunities_per_unit: int
    yield_rate_pct: float
    defect_rate_pct: float
    dpu: float
    dpo: float
    dpmo: float
    sigma_level: float
    line_status: str  # GREEN | AMBER | RED
    pareto_defects: tuple[tuple[str, int, float], ...]


def compute_iou(box_a: BoundingBox, box_b: BoundingBox) -> float:
    """Compute exact Intersection-over-Union (IoU) in [0.0, 1.0]."""
    inter_x1 = max(box_a.x1, box_b.x1)
    inter_y1 = max(box_a.y1, box_b.y1)
    inter_x2 = min(box_a.x2, box_b.x2)
    inter_y2 = min(box_a.y2, box_b.y2)

    inter_w = max(0.0, inter_x2 - inter_x1)
    inter_h = max(0.0, inter_y2 - inter_y1)
    inter_area = inter_w * inter_h
    if inter_area == 0.0:
        return 0.0

    union_area = box_a.area + box_b.area - inter_area
    if union_area <= 0.0:
        return 0.0
    return inter_area / union_area


def _containment_ratio(inner: BoundingBox, outer: BoundingBox) -> float:
    """Fraction of inner box area that lies inside outer box."""
    if inner.area <= 0.0:
        return 0.0
    inter_w = max(0.0, min(inner.x2, outer.x2) - max(inner.x1, outer.x1))
    inter_h = max(0.0, min(inner.y2, outer.y2) - max(inner.y1, outer.y1))
    return (inter_w * inter_h) / inner.area


def non_max_suppression(
    boxes: Sequence[BoundingBox],
    iou_threshold: float = 0.5,
    score_threshold: float = 0.25,
    class_aware: bool = True,
) -> list[BoundingBox]:
    """Apply greedy Non-Maximum Suppression (NMS) to raw object detections."""
    candidates = [b for b in boxes if b.confidence >= score_threshold]
    candidates.sort(key=lambda b: b.confidence, reverse=True)

    kept: list[BoundingBox] = []
    for box in candidates:
        suppressed = False
        for kept_box in kept:
            if class_aware and box.label.lower() != kept_box.label.lower():
                continue
            if compute_iou(box, kept_box) >= iou_threshold:
                suppressed = True
                break
        if not suppressed:
            kept.append(box)
    return kept


def _point_on_segment(
    px: float,
    py: float,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    eps: float = 1e-9,
) -> bool:
    cross = (py - ay) * (bx - ax) - (px - ax) * (by - ay)
    if abs(cross) > eps:
        return False
    dot = (px - ax) * (bx - ax) + (py - ay) * (by - ay)
    if dot < -eps:
        return False
    sq_len = (bx - ax) ** 2 + (by - ay) ** 2
    return dot <= sq_len + eps


def point_in_polygon(
    point: tuple[float, float],
    polygon: Sequence[tuple[float, float]],
) -> bool:
    """Return True if point is inside or on the boundary of a 2D polygon."""
    n = len(polygon)
    if n < 3:
        return False

    px, py = point
    inside = False
    for i in range(n):
        ax, ay = polygon[i]
        bx, by = polygon[(i + 1) % n]
        if _point_on_segment(px, py, ax, ay, bx, by):
            return True
        if (ay > py) != (by > py):
            x_intersect = ax + (py - ay) * (bx - ax) / (by - ay)
            if px < x_intersect:
                inside = not inside
    return inside


def evaluate_ppe_compliance(
    detections: Sequence[BoundingBox],
    danger_zones: Sequence[DangerZone] | None = None,
    require_helmet: bool = True,
    require_vest: bool = True,
    nms_iou_threshold: float = 0.5,
    score_threshold: float = 0.30,
) -> PpeFrameReport:
    """Evaluate worker PPE compliance and polygon danger-zone intrusions."""
    filtered = non_max_suppression(
        detections,
        iou_threshold=nms_iou_threshold,
        score_threshold=score_threshold,
        class_aware=True,
    )

    workers = [b for b in filtered if b.label.lower() in {"person", "worker"}]
    helmets = [b for b in filtered if b.label.lower() in {"helmet", "hardhat"}]
    vests = [b for b in filtered if b.label.lower() in {"vest", "safety_vest"}]
    zones = tuple(danger_zones or ())

    violations: list[PpeViolation] = []
    compliant_workers = 0

    for idx, worker in enumerate(workers, start=1):
        worker_has_violation = False

        # Head region spans top 40% (with slight headroom above box top for hardhats)
        head_region = BoundingBox(
            x1=worker.x1 - worker.width * 0.1,
            y1=max(0.0, worker.y1 - worker.height * 0.15),
            x2=worker.x2 + worker.width * 0.1,
            y2=worker.y1 + worker.height * 0.40,
            label="head_region",
        )
        # Torso region spans 15%..75% down from top
        torso_region = BoundingBox(
            x1=worker.x1,
            y1=worker.y1 + worker.height * 0.15,
            x2=worker.x2,
            y2=worker.y1 + worker.height * 0.75,
            label="torso_region",
        )

        if require_helmet:
            has_helmet = any(_containment_ratio(h, head_region) >= 0.35 for h in helmets)
            if not has_helmet:
                worker_has_violation = True
                violations.append(
                    PpeViolation(
                        worker_index=idx,
                        violation_type="MISSING_HELMET",
                        severity="HIGH",
                        details=f"Worker #{idx} has no detected safety helmet in head zone.",
                        worker_box=worker,
                    )
                )

        if require_vest:
            has_vest = any(_containment_ratio(v, torso_region) >= 0.35 for v in vests)
            if not has_vest:
                worker_has_violation = True
                violations.append(
                    PpeViolation(
                        worker_index=idx,
                        violation_type="MISSING_VEST",
                        severity="HIGH",
                        details=f"Worker #{idx} is missing a high-visibility safety vest.",
                        worker_box=worker,
                    )
                )

        for zone in zones:
            if point_in_polygon(worker.foot_point, zone.polygon) or point_in_polygon(
                worker.center, zone.polygon
            ):
                worker_has_violation = True
                violations.append(
                    PpeViolation(
                        worker_index=idx,
                        violation_type="DANGER_ZONE_INTRUSION",
                        severity="CRITICAL",
                        details=f"Worker #{idx} entered restricted zone '{zone.name}' ({zone.zone_id}).",
                        worker_box=worker,
                    )
                )

        if not worker_has_violation:
            compliant_workers += 1

    total_workers = len(workers)
    compliance_rate = 100.0 if total_workers == 0 else round((compliant_workers / total_workers) * 100.0, 2)

    if any(v.severity == "CRITICAL" for v in violations):
        status = "CRITICAL_STOP"
    elif violations:
        status = "ACTION_REQUIRED"
    else:
        status = "COMPLIANT"

    return PpeFrameReport(
        workers_detected=total_workers,
        compliant_workers=compliant_workers,
        compliance_rate_pct=compliance_rate,
        violations=tuple(violations),
        filtered_detections_count=len(filtered),
        iso_45001_status=status,
    )


def _dpmo_to_sigma(dpmo: float) -> float:
    """Convert DPMO to standard Six Sigma level (with 1.5-sigma shift)."""
    if dpmo <= 0.0:
        return 6.0
    if dpmo >= 933_193.0:
        return 0.0
    # Accurate standard Six Sigma approximation (Abramowitz & Stegun / Beasley-Springer)
    p = min(max(dpmo / 1_000_000.0, 1e-9), 1.0 - 1e-9)
    # Use inverse error function approximation for Z = Phi^-1(1 - p)
    t = math.sqrt(-2.0 * math.log(min(p, 1.0 - p)))
    c0, c1, c2 = 2.515517, 0.802853, 0.010328
    d1, d2, d3 = 1.432788, 0.189269, 0.001308
    z = t - (c0 + c1 * t + c2 * t * t) / (1.0 + d1 * t + d2 * t * t + d3 * t * t * t)
    if p > 0.5:
        z = -z
    sigma = z + 1.5
    return round(min(max(sigma, 0.0), 6.0), 2)


def calculate_qc_metrics(
    units_inspected: int,
    defects_found: int,
    opportunities_per_unit: int = 1,
    defect_types: Mapping[str, int] | None = None,
) -> QcMetricsReport:
    """Calculate industrial Defect QC metrics: Yield, DPU, DPO, DPMO, Sigma, Pareto."""
    if units_inspected <= 0:
        raise ValueError("units_inspected must be > 0")
    if defects_found < 0:
        raise ValueError("defects_found must be >= 0")
    if opportunities_per_unit <= 0:
        raise ValueError("opportunities_per_unit must be > 0")

    dpu = defects_found / units_inspected
    total_opportunities = units_inspected * opportunities_per_unit
    dpo = defects_found / total_opportunities
    dpmo = dpo * 1_000_000.0
    # First-pass yield approximation exp(-DPU) capped nicely when defects <= units
    yield_rate = max(0.0, (units_inspected - min(defects_found, units_inspected)) / units_inspected) * 100.0
    defect_rate = (defects_found / units_inspected) * 100.0
    sigma = _dpmo_to_sigma(dpmo)

    if dpmo <= 6_210.0:  # >= 4.0 sigma
        line_status = "GREEN"
    elif dpmo <= 66_807.0:  # >= 3.0 sigma
        line_status = "AMBER"
    else:
        line_status = "RED"

    pareto: list[tuple[str, int, float]] = []
    if defect_types:
        total_typed = sum(max(v, 0) for v in defect_types.values())
        if total_typed > 0:
            for dtype, count in sorted(defect_types.items(), key=lambda kv: kv[1], reverse=True):
                if count > 0:
                    pareto.append((dtype, count, round((count / total_typed) * 100.0, 2)))

    return QcMetricsReport(
        units_inspected=units_inspected,
        defects_found=defects_found,
        opportunities_per_unit=opportunities_per_unit,
        yield_rate_pct=round(yield_rate, 2),
        defect_rate_pct=round(defect_rate, 2),
        dpu=round(dpu, 4),
        dpo=round(dpo, 6),
        dpmo=round(dpmo, 1),
        sigma_level=sigma,
        line_status=line_status,
        pareto_defects=tuple(pareto),
    )
