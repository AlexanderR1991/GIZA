"""Reproducible, one-dimensional constraints. Nothing in the vault is read."""
import hashlib
from itertools import accumulate
import json
from pathlib import Path

from . import __version__

ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / "exchange/vera-request.v1.json"
REPORT = ROOT / "exchange/roof.v1.json"
LEDGER = ROOT / "data/petrie-1883.json"
SCOPE = "eg.giza.khufu.kc.roof"
UNIT = "0.1 British imperial inch"
FAMILY = "petrie-survey"
URL = "https://pdfs.petrieproject.com/cu31924012038927.pdf#page=120"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True,
                       allow_nan=False) + "\n").encode()


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), "Duplicate keys")
    return dict(pairs)


def load(path):
    raw = Path(path).read_bytes()
    require(len(raw) < 1_000_000, "Metadata packet too large")
    obj = json.loads(raw, object_pairs_hook=unique)
    require(isinstance(obj, dict), "Expected a JSON record")
    return obj


def check_request(request):
    constants = {"schema": "vera.giza.request/v1", "id": "VERA-KHUFU-001",
                 "site": "khufu", "scope": SCOPE, "epoch": "petrie-1883",
                 "observable": "visible_width_south_minus_north",
                 "output": "paired_profiles_1d"}
    require(all(request.get(k) == v for k, v in constants.items())
            and request.get("geometry_authority") is False
            and set(request) == set(constants) | {"geometry_authority", "question"},
            "Unrecognised Vera request, scope or authority")
    q = request["question"]
    require(isinstance(q, list) and len(q) == 2 and
            all(isinstance(s, str) and 0 < len(s) <= 300 for s in q), "Missing DE/EN question")


def integers(seq, size):
    return (isinstance(seq, list) and len(seq) == size and
            all(type(n) is int and abs(n) <= 10000 for n in seq))


def compile_report(book, request):
    """Integer tenths avoid rounding before taking differences. Validate redundant columns."""
    check_request(request)
    require(book.get("schema") == "giza.roof-ledger/v1" and book.get("scope") == SCOPE
            and book.get("unit") == UNIT and book.get("frame") == "local_east_visible_edge_to_west"
            and book.get("uncertainty", "missing") is None, "Frame, unit or uncertainty drift")
    source = book["source"]
    require(source["url"] == URL and source["id"] == request["epoch"]
            and source["family"] == FAMILY and source["media_included"] is False,
            "Unexpected source or media")
    stations = {}
    for side in ("north", "south"):
        a = book[side]["visible_widths"]
        b = book[side]["visible_stations"]
        require(integers(a, 9) and integers(b, 10) and min(a) > 0 and b[-1] == 4123,
                f"Invalid {side} measurements")
        require(list(accumulate(a, initial=0)) == b, f"{side} cumulative column disagrees")
        stations[side] = b
    deltas = [s - n for n, s in zip(book["north"]["visible_widths"],
                                     book["south"]["visible_widths"])]
    require(integers(book["printed_inner_deltas"], 7)
            and deltas[1:-1] == book["printed_inner_deltas"], "End-width conflict")
    offsets = [s - n for n, s in zip(stations["north"][1:-1], stations["south"][1:-1])]
    printed = book["printed_skew"]
    require(len(printed) == 8 and printed[3] is None and
            all(k == 3 or (type(v) is int and v == offsets[k]) for k, v in enumerate(printed)),
            "Joint offset conflict or silent repair")
    require(book["unresolved"] == [{"joint": 4, "column": "Skew",
            "reading": "unclear_decimal_mark", "status": "open"}], "Lost open reading")
    beams = []
    for i, diff in enumerate(deltas):
        beams.append({"id": f"{SCOPE}.b{i+1:02d}", "number": i+1, "edge": i in (0, 8),
                      "north": book["north"]["visible_widths"][i],
                      "south": book["south"]["visible_widths"][i], "delta": diff})
    return {
        "schema": "giza.profiles/v1", "generator": __version__,
        "request": request["id"], "request_sha256": digest(encode(request)),
        "ledger_sha256": digest(encode(book)),
        "source": {k: source[k] for k in ("id", "url", "family", "locator")},
        "scope": SCOPE, "epoch": "published_1883", "unit": UNIT, "mm_per_tick": "2.54",
        "frame": book["frame"], "stations": stations, "beams": beams,
        "skew_south_minus_north": offsets, "open_readings": book["unresolved"],
        "uncertainty": None, "profile_separation": None, "world_transform": None,
        "edge_overhangs": None, "solid": None, "geometry_authority": False,
        "status": "historical_transcription", "validation": "one_source_arithmetic_only"
    }


def build():
    return compile_report(load(LEDGER), load(REQUEST))


def sync(vera, write=False):
    """A two-way, explicit local exchange. Never executes code in the peer checkout."""
    base = Path(vera).resolve()
    public = base / "public/research"
    channel = public / "giza"
    require(channel.resolve() == channel and channel.is_dir(), "Expected Vera research channel")
    source = channel / "request.v1.json"
    dest = channel / "roof.v1.json"
    require(not source.is_symlink() and not dest.is_symlink(), "Refusing symbolic links")
    incoming = load(source)
    check_request(incoming)
    require(encode(incoming) == encode(load(REQUEST)), "Request changed. Review it before updating the pin.")
    ids = [row["id"] for row in load(public / "nile-sites.v1.json")["sites"]]
    require(ids.count(incoming["site"]) == 1, "No unique matching Vera site")
    compiled = encode(compile_report(load(LEDGER), incoming))
    require(REPORT.read_bytes() == compiled, "Stale exchange. Run build and inspect the diff.")
    if write and (not dest.exists() or dest.read_bytes() != compiled):
        if dest.exists():
            require(load(dest).get("request") == incoming["id"], "Unrelated destination")
        temp = dest.with_suffix(".json.new")
        with temp.open("xb") as output:
            output.write(compiled)
        temp.replace(dest)
    require(dest.read_bytes() == compiled, "Vera snapshot differs from GIZA")
    return {"site": incoming["site"], "request": incoming["id"], "sha256": digest(compiled)}
