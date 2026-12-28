"""One display frame for navigation. No inverse survey or authority for export."""
from math import cos, sin, radians
from . import baselines, corridor, globe, north, stones, study
from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/world.v1.json"


def xyz(frame, point):
    """Rigid local-to-display transform, preserving metres and handedness."""
    x,y,z = point
    a = frame["rotation_z_rad"]
    dx,dy,dz = frame["origin_m"]
    return [dx+cos(a)*x-sin(a)*y, dy+sin(a)*x+cos(a)*y, dz+z]


def frame(origin, status, angle=0):
    return dict(origin_m=origin,rotation_z_rad=angle,placement=status,surveyed=False)


def linear(p, ticks):
    (a,x),(b,y) = ticks
    require(a<=p<=b,"Read within calibrated graphic")
    return x+(p-a)*(y-x)/(b-a)


def evaluate(data):
    require(data["schema"]=="giza.world/v1" and data["units"]=="m" and data["scale"]==1
            and data["frame"]=="Khufu-P25" and data["authority"]=="study_only"
            and data["surveyed_transform"] is None and data["KC"]["pass_points"]==[]
            and data["north"]["pass_points"]==[] and data["KC"]["tie"]=="floor centres"
            and set(data["views"])=={f"{n:02}" for n in range(1,19)}, "Display ties only")
    ref = study.verify()
    raw = load(study.STUDY)
    c = raw["controls"]
    controls = {k:[p*raw["metres_per_inch"] for p in triplet]
                for k,triplet in c["points"].items() if None not in triplet}
    modern = load(stones.BOOK)
    x,y,z = ref["origin_m"]
    w,d = [mm/1000 for mm in modern["chamber"]["extent"]]
    frames = {"P":frame([0,0,0],"Petrie · historische Bezugsachsen"),
              "KC":frame([x-w/2,y+d/2,z],"M26 · Bodenmitten parallel, Lage angenähert")}

    # GPMP north points east of building north. Subtract the D15 centre before rotation.
    survey = data["GPMP"]
    require(survey["baseline_height"] is None and survey["pavement_height"]==60.430
            and survey["building_bearing_arcsec"]==-234,"No observed Z for a trace")
    angle = radians(survey["building_bearing_arcsec"]/3600)
    n0,e0,h0 = [v/1000 for v in modern["base"]["offset"]]
    n,e = globe.DASH_CENTRE_NE
    shift = xyz(frame([0,0,0],"",angle),[e0-e,n0-n,h0-survey["pavement_height"]])
    frames["GP"] = frame(shift,"GPMP · Verkleidungsmitte und Plattform als Bezug",angle)
    frames["PLAN"] = frame([*shift[:2],0],"D15 · reine Draufsicht, Z unbekannt",angle)
    survey_pts = stones.platform(modern["base"])
    station = globe.report()["E1"]
    sn,se = station["gpmp_ne_m"]
    survey_pts["GI.5"] = [se-e0,sn-n0,station["height_alexandria_m"]-h0]
    plan = {key:v["points"] for key,v in baselines.evaluate(load(baselines.BOOK)).items()}

    # Diagram-derived approximate locator. Round before use, no South extension or fit.
    fig = data["north"]["figure7g"]
    u,v,t,b = fig["yellow_uv"]
    lo,hi = [linear(value,fig["u_to_N"]) for value in (u,v)]
    floor,top = [linear(value,fig["v_to_Z"]) for value in (b,t)]
    front = north.evaluate(load(north.BOOK))
    cea = front["fits"]["CEA"][0]
    require(9<hi-lo<9.5 and 1.4<top-floor<1.7 and 90<hi-cea[1]<92 and 18<floor-cea[2]<20,
            "Check CEA drawing against Table 1. Its yellow rectangle is not the measured height.")
    anchor = [round(controls["entrance"][0],1),round(hi-cea[1]),round(floor-cea[2])]
    frames["P23"] = frame(anchor,"P23 · Skizzenlage auf Meter gerundet")
    joint = front["patches"]["CH3"][-1]
    require(abs(joint[0])<.02 and .43<joint[2]<.47,"Revisit lower chevron crossing")
    frames["CH"] = frame([p-q for p,q in zip(anchor,joint)],"E23 · angenommener Bezug zum Giebelkreuz")
    a,b = front["fits"]["Nagoya"][:2]
    north_floor = xyz(frames["P23"],[(a[0]+b[0])/2,a[1],a[2]])
    roof = corridor.evaluate(load(corridor.BOOK))
    frames["K26"] = frame(xyz(frame(north_floor,""),[0,-roof["north_m"],roof["level_m"]]),
                          "K26 · Skizzenlage relativ zum Nagoya-Modell")
    return dict(frames=frames,controls=controls,plan=plan,points=survey_pts,
                chamber_mismatch_mm=[round((u-v)*1000,2) for u,v in zip(ref["room_m"],(w,d))],
                graphic_NZ_m=[round(v,2) for v in (lo,hi,floor,top)])


def report():
    data = load(BOOK)
    result = evaluate(data)
    return dict(source_sha256=digest(encode(data)),authority=data["authority"],
                surveyed_transform=None,scene_count=len(data["views"]),
                control_count=len(result["controls"]),survey_count=len(result["points"]),
                plan_xy=sum(map(len,result["plan"].values())),projected_fields=stones.report()["chamber_fronts"],
                roof_fields=corridor.report()["roof_fields"],verified_whole_blocks=0,
                **{k:result[k] for k in ("frames","chamber_mismatch_mm","graphic_NZ_m")})


if __name__=="__main__":
    print(encode(report()).decode(),end="")
