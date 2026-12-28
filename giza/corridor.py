"""One drawing, two readings. Open hypotheses for the roof underside only."""
from itertools import pairwise, product
from . import nfc
from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/corridor.v1.json"
TRIANGLES = ((0, 1, 2), (0, 2, 3))


def height(face, x, y):
    """Sample exactly the two Blender triangles, not a separately fitted surface."""
    for indices in TRIANGLES:
        (a,b,c),(d,e,f),(g,h,i) = [face[k] for k in indices]
        det = (e-h)*(a-g)+(g-d)*(b-h)
        require(abs(det) > .01, "Degenerate patch")
        u = ((e-h)*(x-g)+(g-d)*(y-h))/det
        v = ((h-b)*(x-g)+(a-g)*(y-h))/det
        if min(u,v,1-u-v) >= -1e-10:
            return u*c + v*f + (1-u-v)*i
    return None


def residual(a, c):
    """Predict A2 without using it to fit the two neighbours."""
    return a[1] - (a[0]+(c[1]-c[0])/(c[2]-c[0])*(a[2]-a[0]))


def comparison(a, c, scale):
    require(len(a)==len(c)==5 and all(x+4<y for chain in (a,c) for x,y in pairwise(chain)),
            "Five ordered joints")
    bounds = {}
    for step in (1,2):
        def jitter(seq):
            return [[v+d for v,d in zip(seq[:3],delta)] for delta in product((-step,step),repeat=3)]
        values = [residual(p,q) for p,q in product(jitter(a),jitter(c))]
        bounds[str(step)] = [round(min(values),3), round(max(values),3)]
    return dict(north_difference_cm=[round((v-u)*100/scale,1) for u,v in zip(a,c)],
                local_A_minus_prediction_px=round(residual(a,c),3),
                extreme_residual_px=bounds)


def interpolate(a,b,t):
    return [x+t*(y-x) for x,y in zip(a,b,strict=True)]


def evaluate(data):
    require(data["schema"]=="giza.corridor/v1" and data["authority"]=="study_only"
            and data["to_front"] is data["to_gpmp"] is data["thickness"] is None
            and data["frame"]=="K26-B-F" and data["source"]=="K26"
            and data["reference"]=="data/nfc.v1.json", "No surveyed transform or stone depth")
    old = load(nfc.BOOK)
    require(old["source"]["image_size"]==[1240,2044] and old["source"]["id"]==data["source"],
            "Use the same drawing")
    scale = data["metre_bar_u"][1]-data["metre_bar_u"][0]
    E,F = data["station_EF"]
    fd,ed = data["station_FE_D"]
    axis,t = data["B_axis_v"],data["display_trim"]
    require(scale==65 and F-E==ed-fd==223 and .03<=t<=.09 and axis==1441
            and data["north_end_u"]==276 and data["A_above_floor_F_px"]==64,
            "Check the common section marks")
    fields,delta = {},{}
    for index,key in enumerate(("east","west")):
        row = data[key]
        a = data["A_v_CDE"][index]
        b = data["B_v_CD"][index]
        require(len(row["B"])==len(row["side"])==5 and 15<=a-b<=18,"Four roof fields per side")
        sides = []
        delta[key] = []
        for (u,v,r,s),(joint,p,q) in zip(row["B"], row["side"],strict=True):
            j = F+fd-joint if index else joint
            require(300<=min(u,r,j) and max(u,r,j)<F and abs(j-u)<9 and abs(joint-p)<=10
                    and 66<(axis-v)*(1-2*index)<84 and abs(axis-s)<6 and 65<a-q<85,
                    "Check roof side, height, station and direction")
            delta[key].append(u-j)
            outer = [(axis-v)/scale,(F-u)/scale,(a-b)/scale]
            inner = [(axis-s)/scale,(F-r)/scale,(a-q)/scale]
            sides.append((interpolate(outer,inner,t),interpolate(outer,inner,1-t)))
        for k,((o1,i1),(o2,i2)) in enumerate(pairwise(sides),1):
            require(o1[1]>o2[1]+.5 and i1[1]>i2[1]+.5,"Reversed section")
            corners = [interpolate(o1,o2,t),interpolate(o1,o2,1-t),
                       interpolate(i1,i2,1-t),interpolate(i1,i2,t)]
            fields[key[0].upper()+str(k)] = corners[::-1] if index else corners

    # Only now read E. No optimisation, including for the height of the roof spring.
    section = data["test_E"]
    y = (F-E)/scale
    curves = {k:[[(u-section["axis_u"])/scale,y,(data["A_v_CDE"][2]-v)/scale] for u,v in section[k]]
              for k in ("roof","east","west","floor")}
    require([round(p[0],2) for p in curves["roof"]]==[-.8,-.6,-.4,.4,.6,.8],"Check E offset")
    tests = []
    for x,y,observed in curves["roof"]:
        hits = [(tag,z) for tag,verts in fields.items() if (z:=height(verts,x,y)) is not None]
        require(len(hits)==1 and hits[0][0]==("W2" if x<0 else "E2"),"No unique point on roof")
        name,model = hits[0]
        tests.append(dict(field=name,x_m=x,model=model,reading=observed,
                          difference_cm=round((observed-model)*100,1)))
    a0,c0 = (old["calibration"][p]["crop"][0] for p in "AC")
    v,cols = old["east_C"]["lower"][1]
    require(v==data["A_v_CDE"][0],"Revisit the joint reading height")
    repeat = data["reread"]
    checks = [comparison([a0+x for x in old["east_joints_A_u"]],[c0+x for x in cols],scale),
              comparison([x for x,v in repeat["A"]],repeat["C"],scale)]
    return dict(fields=fields,curves=curves,tests=tests,checks=checks,outer_minus_side_px=delta,
                north_m=(F-data["north_end_u"])/scale,level_m=data["A_above_floor_F_px"]/scale)


def report():
    data = load(BOOK)
    result = evaluate(data)
    return dict(source_sha256=digest(encode(data)),authority=data["authority"],family="K26",
                roof_fields=len(result["fields"]),solid_stones=0,to_front=None,
                at_E_cm=[r["difference_cm"] for r in result["tests"]],
                outer_minus_side_px=result["outer_minus_side_px"],joints=result["checks"])


if __name__=="__main__":
    print(encode(report()).decode(),end="")
