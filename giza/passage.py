"""Two station books, one metric display. No inferred depths or present-day fixes."""
import argparse
import csv
from math import dist, hypot
from statistics import median
import sys
from . import study
from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/passage.v1.json"
M = .000254  # metres per hundredth of a British inch


def compare(first, second, anchors):
    """Translation only. None stays missing. Evaluation points never fit the shift."""
    require(len(first) == len(second) and len(anchors) >= 3
            and len(set(anchors)) == len(anchors), "Invalid comparison")
    for row in (first, second):
        values = [v for v in row if v is not None]
        require(all(type(v) is int and v > 0 for v in values)
                and all(a < b for a, b in zip(values, values[1:])), "Non-monotone stations")
    offsets = {i: a-b for i, (a, b) in enumerate(zip(first, second), 1)
               if a is not None and b is not None}
    require(set(anchors) <= offsets.keys(), "Missing tie")
    shift = median(offsets[i] for i in anchors)
    return shift, {i: round((v-shift)*M*1000, 3) for i, v in offsets.items()
                   if i not in anchors}


def evaluate(book):
    s, p, view = book["smyth"], book["petrie"], book["display"]
    require(book["schema"] == "giza.passage/v1" and book["unit"] == "0.01 British inch"
            and book["surveyed_transform"] is None and book["authority"] == "study_only"
            and book["frame"] == "Khufu-P25" and view == {
                "junction": "§39", "tie": list(range(1, 9)), "breadth": "Smyth mean",
                "verified_whole_blocks": 0}, "Provisional display only")
    west, east, floor, wall = s["W"], s["E"], p["floor"], p["wall"]
    require(len(floor) == len(west) == len(east) == 21 and len(wall) == 20
            and [i for i, x in enumerate(floor, 1) if x is None] == [9]
            and [e-w for w, e in zip(west, east)] == s["east_minus_west"]
            and all(type(v) is int for v in east+wall)
            and all(a < b for r in (east, wall) for a, b in zip(r, r[1:]))
            and wall[3] < p["scored"] < wall[4], "Check both historical tables")
    shift, check = compare(floor, west, view["tie"])
    require([r[0] for r in s["sections"]] == [4, 7, 8, 11, 15, 21]
            and all(len(r) == 5 and all(v is None or type(v) is int and 4000 < v < 4800
                                        for v in r[1:]) for r in s["sections"])
            and [r[1:].count(None) for r in s["sections"]] == [0,0,2,0,0,1]
            and s["sections"][2][3:] == [None, None] and s["sections"][-1][2] is None
            and s["mean_breadth"] == 4153, "Preserve missing dimensions")
    raw = load(study.STUDY)
    c = raw["controls"]["points"]
    start, alt, end = [c[k] for k in ("entrance", "ascending_start", "ascending_end")]
    junction = [*alt[:2], p["start_z_39"]/100]
    require(p["start_z_39"] + p["rise_39"] == round(end[2]*100)
            and junction[2] != alt[2] and raw["metres_per_inch"] == .0254,
            "Preserve the two elevations")
    def residual(z):
        # Sagittal check in British inches, not a second survey.
        return round((hypot(alt[1]-end[1], end[2]-z)-p["ascending_length"]/100)*25.4, 3)
    def unit(a, b):
        return [(v-u)/dist(a,b) for u, v in zip(a,b)]
    down = unit(start, junction)
    lateral = unit((0,0,0), (-down[1], down[0], 0))
    normal = [-down[2]*lateral[1], down[2]*lateral[0],
              down[0]*lateral[1]-down[1]*lateral[0]]
    def metric(point):
        return [v*.0254 for v in point]
    half = s["mean_breadth"]/2
    marks = {}
    for series, values, offset, x in (("SW", west, shift, -half), ("SE", east, shift, half),
                                      ("PF", floor, 0, -half), ("PW", wall, 0, -half)):
        for i, v in enumerate(values, 1):
            if v is not None:
                marks[f"{series}{i:02}"] = dict(raw=v, s_m=(v+offset)*M, lateral_m=x*M)
    for m in marks.values():
        m["display_m"] = [a*.0254+d*m["s_m"]+e*m["lateral_m"]
                          for a, d, e in zip(start, down, lateral)]
    depths = []
    require([d[0] for d in s["approx_vertical_depths"]] ==
            [20000,30000,40000,45000,60000,70000,80000,100000], "Depth stations changed")
    for value, depth in s["approx_vertical_depths"]:
        require(type(depth) is int and 0 <= depth < 4000, "Invalid vertical depth")
        top = [a*.0254+d*(value+shift)*M for a,d in zip(start,down)]
        depths.append(dict(at_in=value/100, top=top, bottom=[*top[:2],top[2]-depth*M]))
    up = unit(junction, end)
    asc = {key: [a*.0254+u*p[key]*M for a,u in zip(junction,up)]
           for key in ("actual_floor","plug_foot","plug_upper_1883")}
    return dict(marks=marks, vertical_depth_guides=depths, down=down, east=lateral, normal=normal, start=metric(start),
                asc=asc, j39=metric(junction), j64=metric(alt), offset=shift,
                withheld_mm=check, F09_candidates_in=[(floor[i]+west[8]-west[i])/100
                                                      for i in (7,9)],
                F21_E_minus_W_mm=round((east[20]-west[20])*M*1000, 3),
                F20_21_W_difference_mm=round((floor[20]-floor[19]-west[20]+west[19])*M*1000, 3),
                height_conflict_mm=round((alt[2]-junction[2])*25.4, 3),
                ascending_residual_mm=[residual(t[2]) for t in (junction,alt)],
                descending_residual_mm=round((dist(start,junction)-p["intersection"]/100)*25.4,3))


def report():
    book = load(BOOK)
    result = evaluate(book)
    return dict(source_sha256=digest(encode(book)), authority="study_only",
                surveyed_transform=None, verified_whole_blocks=0, **result)


def export(rows, stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["id","raw_in","display_s_m","display_x_m","display_y_m",
                     "display_z_m","authority"])
    for key, row in rows.items():
        writer.writerow([key, row["raw"]/100, round(row["s_m"],6),
                         *(round(v,6) for v in row["display_m"]), "study_only"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--csv", action="store_true", help="Export provisional stations")
    result = report()
    if cli.parse_args().csv:
        export(result["marks"], sys.stdout)
    else:
        print(encode(result).decode(), end="")
