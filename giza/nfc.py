"""Section readings of the North Face Corridor. Never loft across the data gaps."""
from itertools import pairwise
from math import dist
from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/nfc.v1.json"


def evaluate(data):
    require(data["schema"]=="giza.nfc/v1" and data["authority"]=="study_only"
            and data["to_gpmp"] is data["to_front"] is data["east_C"]["depth"] is None
            and data["frame"]=="NFC-A-C-F" and data["source"]["id"]=="K26"
            and data["units"]=="image px from top left", "Local sections only")
    w,h,l=data["dimensions_WHL_m"]
    cal=data["calibration"]
    require([w,h,l]==[2.,2.2,9.3] and
            [[cal[p][axis][2] for axis in ("u","v")] for p in "ACF"] ==
            [[l,2.3],[l,1.6],[w,h]], "Different dimensions refer to different cuts")

    def local(panel,uv):
        vals=[]
        for axis,p,c,zero,extent in zip(("u","v"),uv,cal[panel]["crop"],
                                         cal[panel]["zero"],data["source"]["image_size"],strict=True):
            a,b,measure=cal[panel][axis]
            require(0<=c+p<extent and a<zero<b and .014<measure/(b-a)<.017,
                    "Unexpected crop or scale")
            vals.append(round((zero-p)*measure/(b-a),6))
        u,v=vals
        # East, north, up. C is projected onto the middle plane, not the wall.
        return {"A":[v,u,0],"C":[0,u,v],"F":[u,0,v]}[panel]

    lines={tag:[local(tag[-1],pt) for pt in chain] for tag,chain in data["samples"].items()}
    require(set(lines)=={"east_A","west_A","ridge_C","floor_C","east_F","west_F","roof_F","floor_F"}
            and all(len(chain)>=4 for chain in lines.values()), "Missing section")
    for tag in ("east_A","west_A","ridge_C","floor_C"):
        require(all(a[1]>b[1] for a,b in pairwise(lines[tag])), "Wrong north axis")
    # At F take the nearest independently read samples, without moving them.
    test={}
    for feature,i in (("east",0),("west",0),("ridge",2),("floor",2)):
        curve=lines[feature+("_A" if i==0 else "_C")]
        here=next((p for p in curve if p[1]==0),None)
        require(here is not None, "No reading at station F")
        transverse=lines[("roof" if feature=="ridge" else feature)+"_F"]
        other=min(transverse,key=lambda p:abs(p[2-i]))
        require(abs(other[2-i])<.025 and dist(here,other)<.15,
                "Revisit cross-section registration")
        test[feature]=round(100*(here[i]-other[i]),1)

    fields={}
    for key,count in (("upper",5),("lower",4)):
        rows=data["east_C"][key]
        require(all(len(cols)==count+1 and all(a<b for a,b in pairwise(cols))
                    for _,cols in rows) and all(a[0]<b[0] for a,b in pairwise(rows)),
                "Reversed east elevation")
        for i in range(count):
            chain=[(cols[i],v) for v,cols in rows]+[(cols[i+1],v) for v,cols in reversed(rows)]
            fields[key[0].upper()+str(i+1)]=[local("C",pt) for pt in chain]
    # Compare stations along N only. No adjustment of A to C or extrapolated thickness.
    joints=data["east_joints_A_u"]
    v,cols=data["east_C"]["lower"][1]
    require(v==cal["C"]["zero"][1] and len(joints)==len(cols)
            and all(u in dict(data["samples"]["east_A"]) for u in joints), "Missing control at A")
    delta=[round(100*(local("A",[a,0])[1]-local("C",[c,v])[1]),1)
           for a,c in zip(joints,cols)]
    require(max(map(abs,delta))<15, "Compare stations again before extending the wall")
    return dict(lines=lines,fields=fields,delta_cm=delta,at_F_cm=test)


def report():
    data=load(BOOK)
    result=evaluate(data)
    return dict(source_sha256=digest(encode(data)),authority=data["authority"],
                projected_fields=len(result["fields"]),sections=len(result["lines"]),
                samples=sum(map(len,result["lines"].values())),delta_cm=result["delta_cm"],
                at_F_cm=result["at_F_cm"],to_front=None,solid_stones=0)


if __name__=="__main__":
    print(encode(report()).decode(),end="")
