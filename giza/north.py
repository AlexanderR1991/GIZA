"""North face studies. Three different representations, never a fused survey."""
from itertools import pairwise
from math import dist, isfinite
from . import stones
from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/north.v1.json"
FRONT = ("CH1","CH2","CH3","CH4")
EDGES = [(i,i//4*4+(i+1)%4) for i in range(8)] + [(i,i+4) for i in range(4)]


def trim_line(a, b, limits):
    for axis, bound, sign in limits:
        da, db = (sign*(p[axis]-bound) for p in (a,b))
        if min(da,db) < 0:
            if max(da,db) < 0:
                return None
            p = [x+(y-x)*da/(da-db) for x,y in zip(a,b)]
            if da < 0:
                a = p
            else:
                b = p
    return a,b


def drawing(data, calibrator):
    require(data["units"] == calibrator["units"] == "PDF pt from top left" and
            data["frame"] == calibrator["frame"] == "CHEV-XY" and
            data["source"] == calibrator["source"] == "E23" and
            data["window_m"] == [-3.45,3.45,-1.95,4.95], "Unverified print area")
    x,_ = stones.axes(calibrator["x_ticks"])
    z,_ = stones.axes(calibrator["y_ticks"])
    def metres(p):
        return [x(p[0]),z(p[1])]
    def vertex(p):
        return [round(-p[0],6),0,round(p[1],6)]
    paths = {int(i):p for i,p in data["paths"].items()}
    require(all(len(p)==2 and all(isfinite(v) for v in p)
                for chain in paths.values() for p in chain), "Bad printed point")
    roof = paths[626]
    a,mid,b = paths[628]
    require([a,b] == calibrator["joint_ends"] and mid == calibrator["inside"]
            and roof[2] == calibrator["centre_line"][0] and
            paths[661][::-1][1:] == calibrator["lower_left"][:7] and
            paths[638][::-1] == calibrator["lower_left"][7:] and
            paths[630][1:5] == calibrator["lower_right"], "Earlier contours disagree")
    # Use the actual print stroke intersections, not a symmetric roof.
    # A T-junction ends within the line width. Only project that endpoint
    # onto the receiving stroke, never move the stroke or infer a new edge.
    offsets = []
    def join(pt, p, q):
        u,v = q[0]-p[0],q[1]-p[1]
        k = ((pt[0]-p[0])*u+(pt[1]-p[1])*v)/(u*u+v*v)
        match = [p[0]+u*k,p[1]+v*k]
        offsets.append(dist(metres(pt),metres(match)))
        require(0 < k < 1 and offsets[-1] < .006, "Unclear T-junction")
        return match
    east,west = paths[631],paths[627]
    left = paths[639]
    cap = paths[659]
    high = roof[2]
    shapes = {
        "CH1":[mid,high,roof[1],*paths[629][:3],*east[:-1],join(east[-1],a,mid)],
        "CH2":[mid,high,*roof[3:7],join(west[-1],mid,b)],
        "CH3":[mid,a,*calibrator["lower_left"]],
        "CH4":[mid,b,*calibrator["lower_right"]],
        "A":[*left,join(paths[643][0],*roof[:2]),join(paths[652][0],*roof[:2])],
        "B":[join(paths[637][0],*roof[3:5]),*cap[3::-1],join(paths[660][0],*roof[3:5])],
        "C":[*cap[:5],join(paths[650][1],*cap[4:]),join(paths[650][0],*paths[660][2:4]),paths[660][2]],
    }
    limits = [(i//2,bound,(-1)**i) for i,bound in enumerate(data["window_m"])]
    patches,areas = {},{}
    for name,chain in shapes.items():
        poly = list(map(metres,chain))
        for axis,bound,sign in limits:
            poly = stones.cut(poly,axis,bound,sign)
        area = sum(u*s-v*r for (u,v),(r,s) in pairwise(poly+poly[:1]))/2
        require(.25 < abs(area) < 10, "Corrupt contour")
        if area < 0:
            poly.reverse()
        patches[name] = list(map(vertex,poly))
        areas[name] = round(abs(area),4)
    # Isolated or truncated strokes are stored without infill.
    lines = {}
    groups = {i:paths[i] for i in (640,641,642,646,647,648,650,653,656,657)}
    groups.update({626:roof[6:],629:paths[629][2:],630:paths[630][4:],
                   643:[left[-1],paths[643][1]],652:paths[652][1:],
                   659:cap[4:],660:paths[660][2:]})
    # Connections from a truncated line to a second one remain unjoined.
    for key,chain in groups.items():
        for i,(p,q) in enumerate(pairwise(chain)):
            seg = trim_line(metres(p),metres(q),limits)
            if seg and dist(*seg) > .0001:
                lines[f"{key}.{i}"] = list(map(vertex,seg))
    return dict(patches=patches,segments=lines,area_m2=areas,
                join_adjustment_mm=round(1000*max(offsets),3))


def echoes(item):
    """H1 ranges and a separate conflicting simulation assignment. No solid walls."""
    require(item["source"]=="E23" and item["units"]=="m" and item["elevation"]==1.4
            and item["back_surface"] is None, "Depth profiles only")
    output = {}
    for key,sign in zip(("CH3","CH4"),(-1,1)):
        span, band, x, main, alt = item[key]
        require(span==sorted([1.5*sign,0]) and x==sign*.4 and
                0 < band[0] < main < band[1] < 1 and not band[0]<=alt<=band[1]
                and alt==item["CH4" if sign<0 else "CH3"][3], "Unresolved depth reversal")
        def ends(d):
            return [[-u,-d,item["elevation"]] for u in span]
        output[key] = dict(front=ends(0),near=ends(band[0]),far=ends(band[1]),
                           main=[-x,-main,item["elevation"]],
                           alternative=[-x,-alt,item["elevation"]])
    return output


def muons(item):
    require(item["source"]=="P23" and item["frame"]=="NFC-Table1"
            and item["units"]=="m, deg" and item["to_chevron"] is None
            and item["display_slope_deg"]==0, "Horizontal comparison only")
    fits = {}
    for lab in ("Nagoya","CEA"):
        values=item[lab]
        require(len(values)==7 and all(len(p)==2 and p[1]>0 for p in values[:6]),
                "Missing error estimates")
        w,h,length,south,west,floor,slope=[p[0] for p in values]
        require(1.7 < w < 2.2 and 1.7 < h < 2.3 and 9 < length < 10 and
                0 < south < 1 and 0 < floor < 2 and
                (0<west<.1 if lab=="Nagoya" else -.1<west<0) and
                slope-values[-1][1] <= 0 <= slope+values[-1][-1], "Check fit and signs")
        # Table 1 X increases southwards. The figure's x axis points north.
        fits[lab]=[[-west+dx,-d,floor+dz] for d in (south,south+length)
                   for dx,dz in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))]
    return fits


def evaluate(data):
    require(data["schema"]=="giza.north/v1" and data["authority"]=="study_only"
            and data["to_gpmp"] is None, "No georeferencing authority")
    return dict(**drawing(data,load(stones.BOOK)["chevron"]),
                echoes=echoes(data["echoes"]),fits=muons(data["muon"]))


def report():
    data=load(BOOK)
    result=evaluate(data)
    return dict(source_sha256=digest(encode(data)),authority=data["authority"],
                projected_m2=result["area_m2"],join_adjustment_mm=result["join_adjustment_mm"],
                line_segments=len(result["segments"]),echo_profiles=list(result["echoes"]),
                conflict="E23 §3.2 vs Appendix A",fits=list(result["fits"]),
                solid_stones=0,to_gpmp=None)


if __name__=="__main__":
    print(encode(report()).decode(),end="")
