"""Reproduce the local stone studies. Coordinates are NEVER fitted to the old model."""
from itertools import pairwise
from math import isfinite
from .model import ROOT, load, require, digest, encode

BOOK = ROOT / "data/stones.v1.json"
FRAMES = ("KC-NW-floor", "CHEV-XY", "GPMP-2015")


def chamber(item):
    """Integer mm around the interior. Return m for Blender."""
    size = item["extent"]
    levels = item["levels"]
    require(item["units"] == "mm" and size == [10470,5235] and
            levels == [0,1080,2275,3460] and item["entrance"] == 1050, "Room check")
    require(item["masks"] == {"NW6":800,"NW7":800,"SW13":None}, "Review opening masks")
    w, d = size
    corners = {"NW":(0,0), "NE":(w,0), "SE":(w,-d), "SW":(0,-d)}
    # fig: (wall, start corner, course, width sum)
    control = {4:("N","W",1,w-item["entrance"]), 9:("N","W",2,w),
               10:("W","S",1,d), 11:("W","S",2,d), 12:("E","S",1,4765),
               13:("E","N",2,d), 14:("S","W",1,6970), 15:("S","W",2,7520)}
    blocks = {}
    seen = set()
    for row in item["rows"]:
        side, course, start, fig = (row[k] for k in ("side","layer","from","fig"))
        require((side,start,course,sum(r[1] for r in row["items"])) == control.pop(fig),
                "Broken width chain or reversed view")
        x, y = corners[side+start if side in "NS" else start+side]
        dx, dy = {"W":(1,0),"S":(0,1),"N":(0,-1)}[start]
        for name, width, table, diagram in row["items"]:
            require(name not in seen and name not in item["omit"] and
                    (name.startswith(side+"W") or (name=="Monolith" and fig==9)),
                    "Duplicate, omitted or misplaced stone")
            seen.add(name)
            require(type(width) is int and width>0 and all(val is None or
                    (type(val) is int and 0<val<3500) for val in (table,diagram)), "Bad measure")
            u,v = x+dx*width,y+dy*width
            z0 = levels[course-1]
            z1 = item["masks"].get(name,levels[3 if name=="Monolith" else course])
            if z1 is not None:
                # Quads face the inside of the room.
                a,b = (x,y),(u,v)
                if side=="S" or (side=="E" and dy>0):
                    a,b = b,a
                verts = [[p/1000,q/1000,z/1000] for (p,q),z in
                         [(a,z0),(b,z0),(b,z1),(a,z1)]]
                depth = table/1000 if table is not None and table == diagram else None
                blocks[name] = dict(front=verts, side=side, fig=fig, layer=course,
                                    depth=depth, table=table, drawing=diagram,
                                    cropped=name in item["masks"])
            x,y = u,v
    require(not control and len(blocks)==42, "Unexpected number of visible fronts")
    require({k for k,v in blocks.items() if v["depth"] is None} ==
            {"NW9","NW12","WW9","SW6"}, "Review unsupported depths")
    require(blocks["Monolith"]["front"][0]==[7.36,0,1.08] and
            blocks["Monolith"]["depth"]==1.34, "Lintel cross-check")
    return blocks


def axes(ticks):
    (a,p),(b,q) = ticks[0],ticks[-1]
    require(p!=q and a!=b, "Degenerate calibration")
    factor = (b-a)/(q-p)
    def metres(pt):
        return a + (pt-p)*factor
    residual = max(abs(metres(r)-v) for v,r in ticks[1:-1])
    require(residual < .00025, "Tick residual in printed drawing")
    return metres, residual


def cut(poly, axis, bound, sign):
    """Intersect a polygon with one half-plane of the editorial viewing window."""
    result = []
    for a,b in pairwise(poly+[poly[0]]):
        inside = sign*(a[axis]-bound) >= 0
        if inside:
            result.append(a)
        if inside != (sign*(b[axis]-bound) >= 0):
            t = (bound-a[axis])/(b[axis]-a[axis])
            result.append([p+t*(q-p) for p,q in zip(a,b)])
    return result


def chevron(item):
    require(item["units"]=="PDF pt from top left" and item["crop_m"]==[-2.3,2.3,4.75],
            "Unexpected drawing window")
    x,rx = axes(item["x_ticks"])
    y,ry = axes(item["y_ticks"])
    def xy(pt):
        return [x(pt[0]),y(pt[1])]
    joint = item["inside"]
    high,low = item["centre_line"]
    l1,l2,r2,r1 = item["upper_slopes"]
    a,b = item["joint_ends"]
    source = [[joint,a,l1,l2,high], [joint,high,r2,r1,b],
              [joint,a,*item["lower_left"]], [joint,b,*item["lower_right"]]]
    # The outer edge intersections above the plot and out to the sides are
    # excluded. No point beyond Fig 2d is exported as an observation.
    xmin,xmax,ymax = item["crop_m"]
    patches = {}
    for idx,chain in enumerate(source,1):
        poly = list(map(xy,chain))
        for dim,lim,sgn in ((0,xmin,1),(0,xmax,-1),(1,ymax,-1)):
            poly = cut(poly,dim,lim,sgn)
        require(len(poly)>=3 and all(isfinite(u+v) and xmin-1e-6<=u<=xmax+1e-6
                    and -2<=v<=ymax+1e-6 for u,v in poly), "Contour outside drawing")
        if sum(u*v1-u1*v for (u,v),(u1,v1) in pairwise(poly+[poly[0]]))<0:
            poly.reverse()
        patches["CH"+str(idx)] = [[round(-u,6),0,round(v,6)] for u,v in poly]
    def at(a,b,v,i):
        return a[1-i]+(v-a[i])*(b[1-i]-a[1-i])/(b[i]-a[i])
    delta = {}
    for k,(u,v) in item["cross_checks_m"].items():
        if k=="V1":
            d = at(xy(joint),xy(b),u,0)-v
        else:
            d = at(xy(high),xy(low),v,1)-u
        delta[k] = round(d*1000,2)
    require(set(delta)=={"H1","H2","V1"} and max(map(abs,delta.values()))<100,
            "Drawing does not match local profiles to the expected decimetre")
    return dict(patches=patches,profile_delta_mm=delta,tick_residual_mm=[round(v*1000,3) for v in (rx,ry)])


def platform(item):
    require(item["order"]=="N,E,H" and item["offset"]==[100000000,500000000,60000]
            and item["units"]=="mm", "Unexpected GPMP frame")
    coords={**item["controls"], **{f"S{i:02}":p for i,p in enumerate(item["south"],1)}}
    require(len(coords)==17 and set(item["controls"])=={"G1.1","G1.2","G1.4","W-NW"},
            "Check number of stations")
    out={}
    for key,point in coords.items():
        require(len(point)==3 and all(type(v) is int for v in point),"Missing 3D measure")
        n,e,h = [v-b for v,b in zip(point,item["offset"])]
        if key.startswith("S"):
            require(-114050<=n<=-114000 and -52000<e<-13000 and 1920<=h<=1950,
                    "Expected the top edge, not the adjusted northing")
        else:
            require(115000<abs(n)<116000 and 115000<abs(e)<116000 and -700<h<0,
                    "Check control monument")
        out[key] = [e/1000,n/1000,h/1000]
    require(len(set(map(tuple,out.values())))==17 and
            all(a[1]>b[1] for a,b in pairwise(item["south"])), "Duplicate or reordered stations")
    return out


def evaluate(data):
    require(data["schema"]=="giza.stones/v1" and data["authority"]=="study_only"
            and data["to_petrie"] is None, "No shared datum or solid authority")
    for group,frame,key in zip(("chamber","chevron","base"),FRAMES,("M26","E23","D15")):
        require(data[group]["frame"]==frame and data[group]["source"]==key
                and data["sources"][key]["doi"].startswith("https://doi.org/"), "Unbound frame")
    require(data["sources"]["E23"]["campaign"]==data["sources"]["S25"]["campaign"],
            "Shared observations, not two independent campaigns")
    return dict(blocks=chamber(data["chamber"]),north=chevron(data["chevron"]),
                points=platform(data["base"]))


def report():
    data = load(BOOK)
    result = evaluate(data)
    blocks = result["blocks"]
    return {"source_sha256":digest(encode(data)), "authority":"study_only",
            "chamber_fronts":len(blocks),"chevron_patches":len(result["north"]["patches"]),
            "unset_depths":[k for k,v in blocks.items() if v["depth"] is None],
            "cropped":[k for k,v in blocks.items() if v["cropped"]],
            "delta_mm":result["north"]["profile_delta_mm"],
            "tick_residual_mm":result["north"]["tick_residual_mm"],
            "gpmp_points":len(result["points"]), "closed_stones":0, "to_petrie":None}


if __name__=="__main__":
    print(encode(report()).decode(),end="")
