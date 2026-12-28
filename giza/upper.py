"""Local metric profiles, graphic readings and a reversible display placement."""
from math import atan2, degrees, hypot, radians, tan
from . import study
from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/upper.v1.json"
INCH = .0254


def profiles(m):
    """1-C2 faces east, 1-C3 faces south. Coordinates here are in their own planes."""
    a,b = m["f3"],m["f4"]
    require(a["depth"] is b["depth"] is b["round_radius"] is None,
            "No supported depth or radius")
    low,high,h = a["base"],a["top"],a["height"]
    run = low-high
    tl,tr,br,bl = b["angles_TL_TR_BR_BL"]
    require(low>high>0 and h>0 and tl==90 and 90<tr<180 and bl>90
            and abs(tl+tr+br+bl-360)<.001, "Check current profile, Fig. 4 top")
    x,z = b["top"],b["west"]
    slope = tan(radians(bl-90))
    bevel = tan(radians(180-tr))
    # Intersection of the EXTENSIONS. Never include this as a vertex.
    trial = (z+x*bevel)/(bevel-slope)
    # End the lower ruler directly under the upper break. No rounded tip inferred.
    return dict(C2_yz=[[0,0],[low,0],[high,h],[0,h]],
                C3_xz=[[x,-z-x*slope],[0,-z],[0,0],[x,0]],
                C2_length_m=hypot(run,h), C2_angle_deg=degrees(atan2(h,run)),
                C2_closure_mm=round(1000*(hypot(run,h)-a["bevel"]),2),
                C3_virtual_xz=[trial,-z-trial*slope], C3_drop_m=x*slope,
                angle_differences_deg=[round(abs(a["angle"]-v),3) for v in (180-tr,br)],
                extension_deg=180-tr)


def evaluate(d):
    require(d["schema"]=="giza.upper/v1" and d["frame"]=="Khufu-P25"
            and d["origin"]=="KC floor centre" and d["authority"]=="study_only"
            and d["surveyed_transform"] is None, "No surveyed connection")
    m,p,v = d["mlc"],d["petrie"],d["vyse"]
    g,f = m["f8"],m["f2"]
    require(len(d["names"])==len(v["rooms"])==len(g["east"])==len(g["west"])==5
            and all(len(row)==4 and row[3]>row[2]>0 for row in v["rooms"]),
            "Five chambers, keep the ranges")
    span = g["scale5"][1]-g["scale5"][0]
    unit = 5/span
    factor = f["scale1"][1]-f["scale1"][0]
    require(160<span<175 and 65<factor<80 and len(g["east_v"])==len(g["west_v"])==7,
            "Check scale bars for the two separate views")
    levels = {}
    sections, faces, guides = {}, {}, {}
    for view,sign in (("east",1),("west",-1)):
        rows = g[view+"_v"]
        levels[view] = [(rows[0]-y)*unit for y in rows]
        require(all(a>b for a,b in zip(rows,rows[1:])), "Height order")
        for i,(roof,floor) in enumerate(g[view]):
            def project(uv):
                u,w = uv
                return [sign*v["rooms"][i][0]*INCH/2,
                        sign*(g[view+"_axis"]-u)*unit, (rows[0]-w)*unit]
            pair = [[project(q) for q in chain] for chain in (roof,floor)]
            require(min(a[2] for a in pair[0])>max(b[2] for b in pair[1]), "Floor crosses roof")
            sections[f"C{i+1}"+view[0].upper()] = pair
            for key,points in g["fields"].items():
                if key.endswith("C"+str(i+1)) and (key in g["west_ids"])==(view=="west"):
                    faces[key] = [project(q) for q in points]
    require(set(faces)=={"10-C1","10-C2","9-C3","25-C4"}|{f"{n}-C5" for n in range(40,50)}
            and g["west_ids"]==["10-C2","9-C3","25-C4"]
            and g["closure_candidates"]==["10-C1","10-C2","9-C3","25-C4","48-C5"],
            "Check identities, Figures 8 and 9")
    for n in range(1,6):
        for side in (0,-1):
            # East view reads N to S. West reads S to N.
            guides[f"C{n}"+("N" if side==0 else "S")] = [
                sections[f"C{n}W"][0][-1-side], sections[f"C{n}E"][0][side]]
    a = profiles(m)
    y = guides["C2N"][1][1]
    x = sections["C2E"][0][0][0]
    dx = (f["east_u"][1]-f["east_u"][0])/factor
    z2,z3 = levels["east"][3:5]
    faces["1-C2"] = [[x,y+u,z2-m["f3"]["height"]+w] for u,w in a["C2_yz"]]
    open_edge = [[x+dx-m["f4"]["top"]+u,guides["C3N"][1][1],z3+w]
                 for u,w in a["C3_xz"]]
    # Historical stations are a separate 1D ruler. No observed z is implied.
    rulers = {}
    for key,(zero,lines,joints,length) in p["rows"].items():
        require(length==p["walls"][int(key[1])-1][0 if key[2]=="N" else 2]
                and zero==("E" if key.startswith("C4") else "W")
                and all(0<u<length for u in lines+joints), "Check wall and origin")
        sign = 1 if zero=="W" else -1
        def pos(t):
            return sign*(t-length/2)*INCH
        rulers[key] = dict(lines_x_m=list(map(pos,lines)),joints_x_m=list(map(pos,joints)),
                           extent=[pos(0),pos(length)],span_in=round(max(lines)-min(lines),2))
    beam = m["f11"]
    long,short = beam["reported_m"]
    require(beam["target_xyz"] is beam["termination"] is None
            and beam["laser_returns"]==4 and long>short>0, "No endpoint or XYZ")
    diff = g["east_v"][0]-g["east_v"][-1]
    return dict(origin_m=study.verify()["origin_m"],levels_m=levels,sections=sections,
                faces=faces,open_edge=open_edge,profiles=a,guides=guides,rulers=rulers,
                pixel_m=unit, ridge_scale_trial_m=[diff*5/(span+k) for k in (1,-1)],
                roof_vyse_m=v["above_floor"]*INCH,
                KC_width_trial_m=(g['KC_edges'][1]-g['KC_edges'][0])*unit, C2_C3_figure2_m=(f["top_v"][0]-f["top_v"][1])/factor,
                C2_C3_figure8_m=z3-z2, C5_reference_delta_m=round(long-short,3),
                C5_opening_hint_m=[v["rooms"][4][0]*INCH/2,
                   (g["east_axis"]-g["C5_joint_uv"][0])*unit,
                   (g["east_v"][0]-g["C5_joint_uv"][1])*unit])


def report():
    d=load(BOOK)
    return dict(source_sha256=digest(encode(d)),authority="study_only",
                surveyed_transform=None,verified_whole_blocks=0, **evaluate(d))


if __name__=="__main__":
    print(encode(report()).decode(),end="")
