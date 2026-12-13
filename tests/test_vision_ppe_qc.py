"""Tests for Industrial Computer Vision IoU, NMS, PPE & Defect QC engine."""

from __future__ import annotations

import pytest

from learnai_30.vision_ppe_qc import (
    BoundingBox,
    DangerZone,
    calculate_qc_metrics,
    compute_iou,
    evaluate_ppe_compliance,
    non_max_suppression,
    point_in_polygon,
)


def test_compute_iou_identical_disjoint_and_partial() -> None:
    a = BoundingBox(0, 0, 10, 10, "person", 0.9)
    b = BoundingBox(0, 0, 10, 10, "person", 0.8)
    c = BoundingBox(20, 20, 30, 30, "person", 0.7)
    d = BoundingBox(5, 0, 15, 10, "person", 0.85)  # overlap 5x10=50, union=150 => 1/3
    assert compute_iou(a, b) == pytest.approx(1.0)
    assert compute_iou(a, c) == pytest.approx(0.0)
    assert compute_iou(a, d) == pytest.approx(1.0 / 3.0, rel=1e-4)


def test_bounding_box_rejects_invalid_coords_and_confidence() -> None:
    with pytest.raises(ValueError):
        BoundingBox(10, 0, 5, 10, "person")
    with pytest.raises(ValueError):
        BoundingBox(0, 0, 10, 10, "person", confidence=1.5)


def test_non_max_suppression_filters_duplicates_and_low_scores() -> None:
    boxes = [
        BoundingBox(10, 10, 110, 210, "person", 0.95),
        BoundingBox(14, 12, 112, 208, "person", 0.82),  # high IoU duplicate
        BoundingBox(15, 15, 105, 205, "vest", 0.88),  # different class -> kept when class_aware
        BoundingBox(300, 300, 350, 350, "person", 0.10),  # below score threshold
    ]
    kept_aware = non_max_suppression(boxes, iou_threshold=0.5, score_threshold=0.25, class_aware=True)
    assert len(kept_aware) == 2
    assert {b.label for b in kept_aware} == {"person", "vest"}

    kept_agnostic = non_max_suppression(boxes, iou_threshold=0.5, score_threshold=0.25, class_aware=False)
    assert len(kept_agnostic) == 1
    assert kept_agnostic[0].confidence == 0.95


def test_point_in_polygon_inside_outside_and_boundary() -> None:
    square = ((0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0))
    assert point_in_polygon((50.0, 50.0), square) is True
    assert point_in_polygon((0.0, 50.0), square) is True  # boundary
    assert point_in_polygon((150.0, 50.0), square) is False


def test_ppe_compliance_all_compliant_worker() -> None:
    detections = [
        BoundingBox(100, 100, 200, 300, "person", 0.94),
        BoundingBox(120, 95, 180, 145, "helmet", 0.91),
        BoundingBox(115, 155, 185, 235, "vest", 0.89),
    ]
    zone = DangerZone("Z-FORK-1", "Forklift Lane A", ((400, 200), (600, 200), (600, 400), (400, 400)))
    report = evaluate_ppe_compliance(detections, danger_zones=[zone])
    assert report.workers_detected == 1
    assert report.compliant_workers == 1
    assert report.compliance_rate_pct == 100.0
    assert report.violations == ()
    assert report.iso_45001_status == "COMPLIANT"


def test_ppe_compliance_flags_missing_helmet_vest_and_zone_intrusion() -> None:
    detections = [
        BoundingBox(450, 220, 530, 380, "person", 0.92),  # foot=(490, 380) inside forklift lane, no helmet/vest
    ]
    zone = DangerZone("Z-PRESS", "Hydraulic Press Zone", ((400, 200), (600, 200), (600, 400), (400, 400)))
    report = evaluate_ppe_compliance(detections, danger_zones=[zone])
    assert report.workers_detected == 1
    assert report.compliant_workers == 0
    assert report.compliance_rate_pct == 0.0
    assert report.iso_45001_status == "CRITICAL_STOP"
    v_types = {v.violation_type for v in report.violations}
    assert v_types == {"MISSING_HELMET", "MISSING_VEST", "DANGER_ZONE_INTRUSION"}


def test_qc_metrics_dpmo_yield_sigma_and_pareto() -> None:
    qc = calculate_qc_metrics(
        units_inspected=1000,
        defects_found=20,
        opportunities_per_unit=5,
        defect_types={"scratch": 12, "dent": 5, "misaligned_label": 3},
    )
    # DPO = 20 / 5000 = 0.004 => DPMO = 4000
    assert qc.dpmo == pytest.approx(4000.0)
    assert qc.yield_rate_pct == pytest.approx(98.0)
    assert qc.line_status == "GREEN"
    assert qc.sigma_level >= 4.0
    assert qc.pareto_defects[0] == ("scratch", 12, 60.0)


def test_qc_metrics_red_line_and_validation() -> None:
    qc = calculate_qc_metrics(units_inspected=100, defects_found=15, opportunities_per_unit=1)
    assert qc.dpmo == pytest.approx(150_000.0)
    assert qc.line_status == "RED"
    with pytest.raises(ValueError):
        calculate_qc_metrics(units_inspected=0, defects_found=0)
