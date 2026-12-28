"""Private 1-D consistency check for an already rectified line. No mesh export."""

import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _number(value):
    _require(type(value) in (float, int) and math.isfinite(value), "Endliche Zahl erforderlich.")
    return Fraction(str(value))


def _verified(vault, folder, digest, suffix=""):
    _require(isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest),
             "Ungültige SHA-256-Kennung.")
    path = vault / folder / (digest + suffix)
    _require(not any(p.is_symlink() for p in (vault, path.parent, path)) and path.is_file(),
             "Beleg oder Objekt fehlt oder ist verknüpft.")
    with path.open("rb") as stream:
        _require(hashlib.file_digest(stream, "sha256").hexdigest() == digest,
                 "Prüfsumme stimmt nicht.")
        if folder == "records":
            stream.seek(0)
            return json.load(stream)


def _source_object(vault, digest, origin):
    _verified(vault, "objects", digest)
    binding = vault / "origins" / digest
    _require(not binding.parent.is_symlink() and not binding.is_symlink() and binding.is_file()
             and binding.read_bytes() == origin.encode(), "Herkunft nicht bestätigt.")


def _receipt(vault, digest, kinds):
    record = _verified(vault, "records", digest, ".json")
    _require(record["schema"] == "giza.intake/v1" and record["kind"] in kinds and
             record["local_only"] is True and record["publish"] is False,
             "Passender privater Eingangsbeleg erforderlich.")
    _source_object(vault, record["sha256"], record["origin"])
    if record["kind"] == "video":
        frame = record.get("frame", {})
        _require(frame.get("parent_sha256") == record["sha256"] and
                 frame.get("origin") == record["origin"], "Video braucht zugehörigen Bildauszug.")
        _source_object(vault, frame["sha256"], record["origin"])
    return record


def evaluate(spec, *, vault=Path(".local/vault")):
    """Return residuals for every mark. Report an edge width only on a pass."""
    _require(spec["schema"] == "giza.profile/v1" and spec["mode"] in ("synthetic", "real"),
             "Profiltyp fehlt.")
    _require(spec["basis"] in ("rectified-line", "ruler") and
             isinstance(spec["profile_locator"], str) and spec["profile_locator"].strip(),
             "Entzerrte Profilachse oder Maßstab und Fundstelle erforderlich.")
    provenance = {}
    if spec["mode"] == "real":
        image = _receipt(Path(vault), spec["image_receipt"], ("image", "video"))
        survey = _receipt(Path(vault), spec["survey_receipt"], ("text", "pdf"))
        _require(image["origin"] != survey["origin"] and image["source"] != survey["source"] and
                 isinstance(spec["survey_locator"], str) and spec["survey_locator"].strip(),
                 "Externe Vermessung mit eigener Herkunft und Fundstelle erforderlich.")
        provenance = {k: spec[k] for k in ("image_receipt", "survey_receipt", "survey_locator")}
    limit = _number(spec["limit_mm"])
    uncertainty = spec["reference_uncertainty_mm"]
    _require(limit > 0 and (uncertainty == "unknown" or _number(uncertainty) > 0),
             "Positive Toleranz und Messunsicherheit oder unknown erforderlich.")

    marks = []
    for group, minimum in (("controls", 3), ("checks", 2)):
        rows = spec[group]
        _require(isinstance(rows, list) and len(rows) >= minimum, "Zu wenige Marken.")
        for row in rows:
            key = row["id"]
            _require(isinstance(key, str) and re.fullmatch("[A-Za-z0-9_-]{1,48}", key),
                     "Ungültige Marken-ID.")
            marks.append((key, _number(row["px"]), _number(row["mm"]), group))
    for index in range(3):
        _require(len({p[index] for p in marks}) == len(marks), "Doppelte ID oder Position.")
    controls = marks[:len(spec["controls"])]
    xs = [x for _, x, _, _ in controls]
    edges = spec["edges_px"]
    _require(isinstance(edges, list) and len(edges) == 2, "Zwei Kanten erforderlich.")
    left, right = map(_number, edges)
    _require(0 <= min(xs) <= left < right <= max(xs) and
             all(min(xs) <= x <= max(xs) for _, x, _, _ in marks), "Keine Extrapolation.")

    # Only the control group enters the fit. Compare before rounding for display.
    x0 = sum(xs) / len(xs)
    y0 = sum(y for _, _, y, _ in controls) / len(controls)
    slope = sum((x - x0) * (y - y0) for _, x, y, _ in controls) / sum((x - x0)**2 for x in xs)
    _require(slope > 0, "Profilachse muss in Richtung steigender Millimeterwerte verlaufen.")
    intercept = y0 - slope * x0
    residuals = []
    for key, x, y, group in marks:
        error = slope * x + intercept - y
        residuals.append({"id": key, "group": group, "residual_mm": float(error),
                          "within_limit": abs(error) <= limit})
    passed = all(row["within_limit"] for row in residuals)
    report = {"schema": "giza.profile-result/v1", "mode": spec["mode"], **provenance,
              "profile_locator": spec["profile_locator"], "publish": False,
              "calibration_passed": passed, "certified": False, "limit_mm": float(limit),
              "reference_uncertainty_mm": uncertainty, "residuals": residuals,
              "mm_per_px": float(slope), "offset_mm": float(intercept)}
    if passed:
        report["visible_width_mm"] = float(slope * (right - left))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--vault", type=Path, default=Path(".local/vault"))
    args = parser.parse_args()
    try:
        raw = args.profile.read_bytes()
        result = evaluate(json.loads(raw), vault=args.vault)
        result["profile_sha256"] = hashlib.sha256(raw).hexdigest()
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, OverflowError, ValueError) as exc:
        parser.error(str(exc))
    return 0 if result["calibration_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
