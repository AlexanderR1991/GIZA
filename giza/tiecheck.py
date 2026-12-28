"""Local check of a three-point rigid placement against withheld controls in metres.

Read a private JSON packet via stdin. Print only residuals and no transformation.
"""
from argparse import ArgumentParser
import json
from math import dist, hypot, isfinite
import sys
from .model import encode, require, unique


def diff(p, q):
    return [x-y for x, y in zip(p, q, strict=True)]


def inner(p, q):
    return sum(x*y for x,y in zip(p, q, strict=True))


def unit(p):
    length = hypot(*p)
    require(length > 1e-8, "Coincident or collinear controls")
    return [v/length for v in p]


def basis(a, b, c):
    x = unit(diff(b, a))
    u, v, w = unit(diff(c, a))
    normal = [x[1]*w-x[2]*v, x[2]*u-x[0]*w, x[0]*v-x[1]*u]
    sine = hypot(*normal)
    require(sine >= .01, "Unstable control triangle")
    z = unit(normal)
    i, j, k = z
    y = [j*x[2]-k*x[1], k*x[0]-i*x[2], i*x[1]-j*x[0]]
    return (x, y, z), sine


def evaluate(packet):
    require(isinstance(packet,dict) and set(packet)=={"units","fit","holdout"}
            and packet["units"]=="m", "Two right-handed metric frames required")
    fit, withheld = packet["fit"], packet["holdout"]
    require(isinstance(fit,list) and len(fit)==3 and isinstance(withheld,list)
            and 1<=len(withheld)<=500, "Three controls and at least one separate check")
    rows = fit+withheld
    for row in rows:
        require(isinstance(row,dict) and set(row)=={"id","source","target"}
                and type(row["id"]) is str and 0<len(row["id"].strip())<=80,
                "Invalid control")
        for p in (row["source"],row["target"]):
            require(isinstance(p,list) and len(p)==3 and
                    all(type(v) in (float,int) and abs(v)<=1e8 and isfinite(v) for v in p),
                    "Expected three finite metre coordinates")
    require(len({r["id"].strip() for r in rows})==len(rows),"Reused control name")
    src, dst = [[r[key] for r in rows] for key in ("source","target")]
    for series in (src,dst):
        require(len(set(map(tuple,series)))==len(rows),"Repeated point")
    axes, s = basis(*src[:3])
    target, t = basis(*dst[:3])

    def residual(p, q):
        # Resolve in source frame and compose in target frame. No scale fit.
        local = [inner(axis,diff(p,src[0])) for axis in axes]
        prediction = [inner(component,local) for component in zip(*target)]
        return 1000*dist(prediction,diff(q,dst[0]))

    errors = [residual(p,q) for p,q in zip(src,dst)]
    return dict(authority="diagnostic_only",geometry_authority=False,
                triangle_sines=[s,t],fit_mm=errors[:3],holdout_mm=errors[3:],
                max_holdout_mm=max(errors[3:]),
                rms_holdout_mm=hypot(*errors[3:])/len(withheld)**.5,
                out_of_plane_m=[abs(inner(diff(p,src[0]),axes[2])) for p in src[3:]])


def demo():
    """Synthetic right-angle rotation and translation, with a 10 mm check error."""
    return dict(units="m",fit=[
        dict(id="A",source=[0,0,0],target=[7,-2,3]),
        dict(id="B",source=[3,0,0],target=[7,1,3]),
        dict(id="C",source=[0,4,0],target=[3,-2,3])],
        holdout=[dict(id="D",source=[1,1,2],target=[6,-1,5.01])])


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--demo",action="store_true",help="Run synthetic example")
    args=cli.parse_args()
    try:
        if args.demo:
            packet=demo()
        else:
            raw=sys.stdin.buffer.read(1_000_001)
            require(len(raw)<=1_000_000,"Packet too large")
            packet=json.loads(raw,object_pairs_hook=unique)
        print(encode(dict(synthetic=args.demo,**evaluate(packet))).decode(),end="")
    except (ValueError,TypeError,OverflowError,RecursionError):
        cli.error("Invalid or degenerate control set. See docs/passpunkte.md.")
