"""GIZA 07. Separate historical observations, counterchecks and display hypotheses."""
from math import cos, sin, hypot, sqrt, radians, isclose
from .model import ROOT, digest, encode, load, require
from .study import STUDY

BOOK = ROOT / "data/scales.v1.json"
INCH = .0254


def plateau(data):
    a = radians(-data["grid_azimuth_arcmin"]/60)
    pairs = data["pairs"]
    offsets, audit = {}, {}
    bound = (1 + sqrt(2)) * .05 * 25.4
    for key in ("12", "13", "23"):
        south, west, direct = pairs[key]
        require(min(south, west, direct) > 0, "Unsigned Petrie distances required")
        d = hypot(south, west)
        offsets[key] = [(south*sin(a) - west*cos(a))*INCH,
                        -(south*cos(a) + west*sin(a))*INCH]
        error = (d-direct)*25.4
        audit[key] = dict(horizontal_m=d*INCH, printed_m=direct*INCH,
                          difference_mm=error, within_tenth_rounding=abs(error) <= bound)
    for x, y, z in zip(offsets["12"], offsets["23"], offsets["13"]):
        require(isclose(x+y, z, abs_tol=1e-8), "Open coordinate triangle")
    dz31, dz32 = data["levels_31_32_m"]
    origins = [[0, 0, 0], [*offsets["12"], dz31-dz32], [*offsets["13"], dz31]]
    solids = {}
    for i, (row, centre) in enumerate(zip(data["forms"], origins, strict=True), 1):
        key = row["id"]
        require(key == "G"+str(i) and min(row["side_in"], row["h_in"]) > 0,
                "Invalid ideal form")
        # Sight azimuth runs clockwise from N, Blender rotates counterclockwise.
        rot = radians(-row["az_arcsec"]/3600)
        x, y, z = centre
        half = row["side_in"]*INCH/2
        corners = [[x+(u*cos(rot)-v*sin(rot))*half, y+(u*sin(rot)+v*cos(rot))*half, z]
                   for u, v in ((-1,-1), (1,-1), (1,1), (-1,1))]
        apex = [x, y, z + row["h_in"]*INCH]
        solids[key] = dict(centre_m=centre, corners_m=corners, apex_m=apex,
                           rotation_rad=rot, height_m=row["h_in"]*INCH, ideal=True)
    third = data["forms"][2]
    return dict(forms=solids, comparisons=audit, rounding_limit_mm=bound,
                alternate_g3_top_m=dz31+third["alternative_h_in"]*INCH,
                top_2_minus_1_m=solids["G2"]["apex_m"][2]-solids["G1"]["apex_m"][2])


def antechamber(data):
    p, s = data["p"], data["s"]
    require(data["axis_x_in"] is None and s["door_h"] is None,
            "Do not infer a surveyed axis or door height")
    ordered = [p[key] for key in ("step","gallery","north","granite","joint2","south",
                                  "joint3","base","end","raised")]
    require(all(b[0] > a[0] and b[1] > a[1] for a, b in zip(ordered, ordered[1:])),
            "Out-of-order stations")
    # Explicit section alignment. No scale fit and no fitting of individual joints.
    keys = ("step", "gallery", "granite", "joint2", "joint3", "end")
    series = [p[k][0]-p["step"][0] for k in keys]
    checks = {k: (v-w)*25.4 for k, v, w in zip(keys, series, s["floor_e"], strict=True)}
    delta = p["raised"][2]-p["end"][2]
    x = data["display_x_in"]
    origin = [x*INCH, -p["north"][1]*INCH, data["p_floor_n_in"]*INCH]
    # Local Smyth frame, centred between the two upper side walls. No blind backs.
    def local(e, south, height):
        return [e*INCH, -south*INCH, height*INCH]
    patches, profiles, boundaries = {}, {}, {}
    top = s["height_e"]
    for side, sign, offset in zip(("E","W"), (1,-1), s["offset_below_roof_ew"]):
        edge = s["room_width"]/2
        exposed = edge-(s["lining_e"] if side=="E" else s["back_w"]+s["depth"])
        back = sign*(exposed+s["depth"])
        front = sign*exposed
        lip = top-offset
        last = 0
        for n, (lo, hi) in enumerate(s["grooves_"+side.lower()], 1):
            require(last < lo < hi and n <= 4, "Overlapping grooves")
            start = s["leaf_underside"] if n == 1 else 0
            tag = side+str(n)
            # Finish at the floor plane. On W leave the uncertain hollow above each band open.
            stop = lip-s["west_hollow_radius"] if side=="W" and n > 1 else lip
            pts = [local(back, lo, start), local(back, hi, start),
                   local(back, hi, stop), local(back, lo, stop)]
            patches[tag] = pts if sign==1 else pts[::-1]
            for j, at in enumerate((lo,hi)):
                profiles[tag+str(j)] = [local(front,at,start),local(back,at,start),
                                        local(back,at,stop),local(front,at,stop)]
            last = hi
        require(n == 4, "Four grooves per wall")
        boundaries[side] = [local(sign*edge,0,top), local(sign*edge,last,top)]
    # Only the spanning lower face between the linings, omitting the concealed ends.
    leaf = []
    for side, e in enumerate((s["room_width"]/2-s["lining_e"],
                              -s["room_width"]/2+s["depth"]+s["back_w"])):
        lo = s["plan_leaf_n_ew"][side]-s["plan_north_ew"][side]
        hi = s["plan_leaf_s_ew"][side]-s["plan_north_ew"][side]
        leaf.append([local(e,t,s["leaf_underside"]) for t in (lo,hi)])
    patches["leaf"] = leaf[0]+leaf[1][::-1]
    run = 0
    for i, length in enumerate(s["ceiling_ns"],1):
        half = s["room_width"]/2
        patches["roof"+str(i)] = [local(e,t,top) for e,t in
                                   ((-half,run),(half,run),(half,run+length),(-half,run+length))]
        run += length
    # Relative S measured from the front of the step. Plot independent rows in the diagram.
    return dict(origin_m=origin, patches_m=patches, profiles_m=profiles, boundaries_m=boundaries,
                p_floor_from_step_in=series, p_minus_s_mm=checks, rise_mm=delta*25.4,
                s_rise_approx_mm=s["threshold_approx"]*25.4,
                base_to_raised_mm=(p["raised"][2]-p["base"][2])*25.4,
                floor_length_p_in=p["south"][0]-p["north"][0],
                height_offset_ew_m=(s["offset_below_roof_ew"][0]-s["offset_below_roof_ew"][1])*INCH,
                leaf_plan_minus_text_mm=[(b-a-t)*25.4 for a,b,t in
                    zip(s["plan_leaf_n_ew"],s["plan_leaf_s_ew"],s["leaf_thickness_ew"],strict=True)],
                ceiling_total_in=run, door_height_m=None, lateral_registration=None)


def evaluate(d):
    require(d["schema"]=="giza.scales/v1" and d["authority"]=="study_only"
            and d["metres_per_inch"]==INCH, "Invalid source or authority")
    k = load(STUDY)
    form = d["plateau"]["forms"][0]
    require((form["side_in"], form["h_in"]) == (k["casing"]["side"], k["casing"]["height"]),
            "Khufu casing disagrees with scene 15")
    a = d["ante"]
    require(a["display_x_in"] == k["controls"]["points"]["step_top"][0]
            and [None,-a["p"]["north"][1],a["p_floor_n_in"]] == k["controls"]["points"]["ante_floor"],
            "Check display origin against §64")
    return dict(source_sha256=digest(encode(d)), authority="study_only", verified_whole_blocks=0,
                surveyed_transform=None, plateau=plateau(d["plateau"]), ante=antechamber(a))


def report():
    return evaluate(load(BOOK))


if __name__ == "__main__":
    print(encode(report()).decode(), end="")
