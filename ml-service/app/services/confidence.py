"""Configurable YOLO detection confidence thresholds.

Global floor: YOLO_CONFIDENCE (default 0.55).
Optional per-class overrides: YOLO_CLASS_CONFIDENCE.

Format for YOLO_CLASS_CONFIDENCE (either):
  Obturation:0.55,Impacted tooth:0.50
  {"Obturation": 0.55, "Impacted tooth": 0.50}

Unset env → built-in defaults (Obturation aligned to global after Zenodo eval;
slightly looser Impacted tooth). Set to ``none`` / ``-`` / empty → global only.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from app.core.config import settings

logger = logging.getLogger(__name__)

# Applied when YOLO_CLASS_CONFIDENCE is unset.
# Obturation 0.55 (was 0.65): Zenodo label-assisted A/B — R≈0.5% @0.65 → ~3.8% @0.55
# with overall precision still ~0.90. Impacted tooth stays slightly below global.
_DEFAULT_CLASS_THRESHOLDS: dict[str, float] = {
    "Obturation": 0.55,
    "Impacted tooth": 0.50,
}


def _parse_class_thresholds(raw: str | None) -> dict[str, float]:
    if raw is None:
        return dict(_DEFAULT_CLASS_THRESHOLDS)

    text = raw.strip()
    if not text or text.lower() in {"none", "-", "off", "false"}:
        return {}

    if text.startswith("{"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            logger.warning("Invalid YOLO_CLASS_CONFIDENCE JSON; ignoring overrides")
            return dict(_DEFAULT_CLASS_THRESHOLDS)
        out: dict[str, float] = {}
        if isinstance(data, dict):
            for key, value in data.items():
                try:
                    out[str(key).strip()] = float(value)
                except (TypeError, ValueError):
                    continue
        return out

    out = {}
    for part in text.split(","):
        chunk = part.strip()
        if not chunk:
            continue
        if ":" in chunk:
            name, _, score = chunk.partition(":")
        elif "=" in chunk:
            name, _, score = chunk.partition("=")
        else:
            continue
        name = name.strip()
        try:
            out[name] = float(score.strip())
        except ValueError:
            logger.warning("Skipping bad class threshold entry %r", chunk)
    return out


def global_confidence() -> float:
    return float(settings.yolo_confidence)


def class_thresholds() -> dict[str, float]:
    return _parse_class_thresholds(settings.yolo_class_confidence)


def threshold_for_class(label: str | None) -> float:
    """Return the minimum confidence required for this class label."""
    name = (label or "").strip()
    overrides = class_thresholds()
    if name in overrides:
        return float(overrides[name])
    return global_confidence()


def inference_conf_floor() -> float:
    """Lowest conf passed to Ultralytics so per-class lowers are not NMS-dropped early."""
    floor = global_confidence()
    for value in class_thresholds().values():
        floor = min(floor, float(value))
    return max(0.0, min(1.0, floor))


def passes_threshold(label: str | None, confidence: float) -> bool:
    return float(confidence) >= threshold_for_class(label)


def filter_detections(detections: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Keep detections that meet the global or per-class confidence threshold."""
    out: list[dict[str, Any]] = []
    for det in detections or []:
        try:
            conf = float(det.get("confidence"))  # type: ignore[arg-type]
        except (TypeError, ValueError):
            continue
        label = str(det.get("class") or "")
        if passes_threshold(label, conf):
            out.append(det)
    return out
