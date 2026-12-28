"""Cross-check a historical comparison model. Work in British inches until export."""
from math import asin, atan, sin, cos, degrees, isclose
from statistics import mean

from .model import ROOT, REPORT, load, require, encode, digest, build

STUDY = ROOT / "data/khufu-frames.v1.json"


def dimensions(s, roof):
    require(s["schema"] == "giza.khufu-study/v1" and s["authority"] == "study_only"
            and s["unit"] == "British inch" and s["metres_per_inch"] == 0.0254,
            "Unexpected study frame or unit")
    require(roof["geometry_authority"] is False and roof["solid"] is None
            and roof["unit"] == "0.1 British imperial inch", "Roof is profile data only")
    m = s["metres_per_inch"]
    c, p, a = s["chamber"], s["casing"], s["coffer"]
    for k in ("x", "y", "wall_base", "floor", "ceiling"):
        require(len(c[k]) == 2 and c[k][1] > c[k][0], "Invalid limits")
    angle = degrees(atan(2*p["height"]/p["side"]))
    d, minutes = p["slope_deg_min"]
    require(abs(angle*60 - d*60 - minutes) < p["slope_pm_min"], "Casing slope differs")
    span = roof["stations"]["north"][-1] / 10
    depth = c["y"][1] - c["y"][0]
    level, top = mean(c["floor"]), mean(c["ceiling"])
    course = c["course"]
    first = top - level - (course["count"]-1)*course["mean"]
    lo, hi = course["lowest_visible_range"]
    require(lo <= first <= hi and course["count"] == 5, "Course datum differs")
    require(abs(c["x"][1] - c["x"][0] - span) <= 2*c["x_pm"], "Envelope contradiction")
    require(len(s["floor"]["east_edges_lengths_ns"]) == 6 and
            all(abs(sum(lengths) - depth) < .11 for lengths in s["floor"]["east_edges_lengths_ns"]),
            "Wrong floor strip lengths")
    for chain in s["wall_samples"]["from_corner_by_course"].values():
        require(len(chain) == 4 and all(parts is None or
                (parts == sorted(set(parts)) and parts[0] > 0) for parts in chain),
                "Check course stations")
    length, width, height = a["outer_lwh"]
    n, e, so, w = a["walls_nesw"]
    inner = (length-n-so, width-e-w, height-a["base"])
    require(all(isclose(x, y) and x > 0 for x, y in zip(inner, a["inner_lwd"], strict=True)),
            "Coffer closure failed")
    yaw = asin((a["sw_from_w"]-a["nw_from_w"])/length)
    north = a["nw_from_n"]
    pred = {"ne_from_n": north-width*sin(yaw), "sw_from_s": depth-north-length*cos(yaw),
            "se_from_s": depth-north-length*cos(yaw)+width*sin(yaw)}
    controls = s["controls"]
    require(all(all(v is not None for v in controls["points"][k])
                for pair in controls["segments"] for k in pair), "Unlocated point")
    return {"schema": "giza.study-check/v1", "authority": "study_only",
            "model_source": digest(encode(s)), "roof_source": digest(encode(roof)),
            "apex_m": m*p["height"], "base_m": m*p["side"], "slope_deg": angle,
            "origin_m": [mean(c["x"])*m, mean(c["y"])*m, level*m],
            "room_m": [span*m, depth*m, (top-level)*m],
            "first_visible_in": first, "coffer_yaw_deg": degrees(yaw),
            "coffer_residual_mm": {k: round((pred[k]-v)*25.4, 3) for k, v in a["check_only"].items()},
            "plotted_controls": sum(None not in p for p in controls["points"].values())}


def verify():
    require(REPORT.read_bytes() == encode(build()), "Stale Vera exchange")
    return dimensions(load(STUDY), load(REPORT))
