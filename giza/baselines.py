"""Plan view of the 2015 casing traces. No Z, corners or interpolated masonry."""
from itertools import pairwise
from statistics import linear_regression

from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/baselines.v1.json"
COUNTS = {"N": 16, "E": 25, "S": 13, "W": 30}


def baseline(side, record, offset):
    """Fit the cross-axis to the along-axis. Preserve the published row order."""
    columns = "Adjusted Northing, Easting" if side == "S" else "Northing, Easting"
    rows = record["points"]
    require(record["columns"] == columns and len(rows) == COUNTS[side],
            f"{side}: check column selection and number of observations")
    n0, e0 = offset
    points = []
    for row in rows:
        require(isinstance(row, list) and len(row) == 2 and all(type(v) is int for v in row),
                f"{side}: expected a pair of whole millimetres")
        n, e = row
        points.append([(e - e0) / 1000, (n - n0) / 1000])

    x, y = zip(*points)
    along, across = (x, y) if side in ("N", "S") else (y, x)
    sign = 1 if side in ("N", "E") else -1
    require(all((b - a) * sign > 0 for a, b in pairwise(along))
            and all(abs(u) < 52 for u in along)
            and all(115.1 < sign * v < 115.3 for v in across),
            f"{side}: check GPMP axes, casing foot and station order")

    slope, intercept = linear_regression(along, across)
    max_mm = 1000 * max(abs(v - (slope * u + intercept)) for u, v in zip(along, across))
    return dict(points=points, slope=slope, intercept=intercept, max_mm=max_mm)


def evaluate(data):
    require(data["schema"] == "giza.baselines/v1" and data["authority"] == "study_only"
            and data["to_petrie"] is None and data["z"] is None,
            "No registration or height authority")
    source = data["source"]
    require(source["id"] == "D15" and source["campaign"] == "GDFS-2015"
            and source["doi"] == "https://doi.org/10.1177/030751331610200114"
            and source["copy"] == "https://www.dashfoundation.org/GDFS2015-coordinates-casing.pdf",
            "Check the 2015 supplement")
    require(data["frame"] == "GPMP-2015" and data["units"] == "mm"
            and data["order"] == "N,E" and data["offset"] == [100000000, 500000000]
            and data["sides"].keys() == COUNTS.keys(), "Unexpected GPMP frame or side")
    return {side: baseline(side, data["sides"][side], data["offset"]) for side in COUNTS}


def report():
    data = load(BOOK)
    result = evaluate(data)
    return {"source_sha256": digest(encode(data)), "authority": data["authority"],
            "points_2d": sum(len(r["points"]) for r in result.values()),
            "adjusted_south": len(result["S"]["points"]),
            "max_mm": {side: round(r["max_mm"], 3) for side, r in result.items()},
            "z": None, "to_petrie": None}


if __name__ == "__main__":
    print(encode(report()).decode(), end="")
