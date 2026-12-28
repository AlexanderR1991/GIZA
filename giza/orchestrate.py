"""Plan or lease a batch of local research tasks. Never evaluate source instructions."""
from copy import deepcopy
from graphlib import TopologicalSorter
from pathlib import Path
import time

from . import work
from .model import load, require

# Keep scheduling separate from task text so existing task signatures stay valid.
PRIORITY = {"B01": 100, "B02": 95, "K03": 90, "K04": 85, "K01": 80,
            "K02": 75, "B03": 70, "B04": 65, "K05": 60, "D01": 50,
            "F01": 79, "F02": 78, "F03": 77, "F04": 76, "F05": 79, "F06": 78,
            "F07": 79, "F08": 76, "F09": 77, "F10": 78, "F11": 79, "F12": 76,
            "F13": 75, "F14": 73}
NEEDS = {"B02": ("B01",), "K04": ("K03",)}
BRIEF = {
    "fields": ["outcome", "basis", "locator", "observation", "countercheck", "unknown"],
    "outcomes": ["observation", "conflict", "unknown"],
    "instructions": ["Fundstelle belegen", "Gegenprobe durchführen",
                     "Lücken ausdrücklich nennen", "Bei Konflikt beide Lesarten erhalten"],
    "local_only": True, "publish": False, "geometry_authority": False,
}


def _clearance(local, receipt, author, minimum_until):
    """The operator manages this file. A rights draft by itself grants nothing."""
    path = Path(local) / "clearance" / "K04.json"
    try:
        if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
            return None
        record = load(path)
        if (set(record) == {"schema", "task", "receipt", "reviewer", "until", "allow"}
                and record["schema"] == "giza.clearance/v1" and record["task"] == "K04"
                and record["receipt"] == receipt and record["allow"] is True
                and work.LABEL.fullmatch(record["reviewer"]) and record["reviewer"] != author
                and type(record["until"]) is int and record["until"] >= minimum_until):
            return record
    except (OSError, ValueError, TypeError):
        pass
    return None


def orchestrate(local, workers=(), now=None, *, completed=()):
    """Revalidate all drafts and atomically claim at most one task per worker and role."""
    require(not isinstance(workers, (str, bytes)), "Expected a list of worker IDs")
    workers = tuple(workers)
    require(all(isinstance(w, str) and work.LABEL.fullmatch(w) for w in workers)
            and len(set(workers)) == len(workers), "Invalid or duplicate worker ID")
    with work.queue(local) as db:
        clock = int(time.time()) if now is None else now
        rows = {r["id"]: r for r in work.run(local, "status", now=clock, _db=db)}
        deps = {key: NEEDS.get(key, ()) for key in rows}
        require(all(p in rows for parents in deps.values() for p in parents),
                "Unknown prerequisite")
        order = tuple(TopologicalSorter(deps).static_order())
        ranked = sorted(rows, key=lambda k: (-PRIORITY.get(k, 0), k))
        active = {k: r["owner"] for k, r in rows.items() if r["state"] == "claimed"}
        busy_roles = {rows[k]["role"] for k in active}
        free = sorted(set(workers) - set(active.values()))
        outcomes, blocked, assignments = {}, {}, []
        permit = None
        excluded = {k: set() for k in rows}
        for key in order:
            row = rows[key]
            if key in completed:
                if key in active:
                    blocked[key] = "closed_since_claim"
                else:
                    blocked[key] = "reviewed_in_repository"
                continue
            if row["state"] == "draft":
                try:
                    draft = work.run(local, "read", key, now=clock, _db=db)
                    require(draft["agent"] == row["owner"] and draft["task"]["id"] == key
                            and draft["publish"] is False and draft["state"] == "awaiting_review",
                            "Draft metadata mismatch")
                    outcomes[key] = draft["payload"]["outcome"]
                except (ValueError, KeyError, TypeError, OSError):
                    blocked[key] = "invalid_evidence"
                    continue
            for parent in deps[key]:
                if parent in blocked or outcomes.get(parent) != "observation":
                    state = outcomes.get(parent, "awaiting_observation")
                    blocked[key] = f"requires:{parent}:{blocked.get(parent, state)}"
                    break
                excluded[key].add(rows[parent]["owner"])
            if key in blocked:
                continue
            if key == "K04":
                minimum = clock + (1800 if row["state"] == "open" else 1)
                permit = _clearance(local, rows["K03"]["receipt"], rows["K03"]["owner"], minimum)
                if not permit:
                    blocked[key] = "human_clearance_required"
                    continue
                excluded[key].add(permit["reviewer"])
            if row["owner"] in excluded[key]:
                blocked[key] = "independent_reader_required"

        for key in ranked:
            row, role = rows[key], rows[key]["role"]
            if row["state"] != "open" or key in blocked:
                continue
            if role in busy_roles:
                continue
            agent = next((w for w in free if w not in excluded[key]), None)
            if agent is None:
                continue
            job = work.run(local, "claim", key, agent, now=clock, _db=db)
            if key == "K04":
                require(job["until"] <= permit["until"], "Lease exceeds clearance")
            assignments.append({**job, "agent": agent, "brief": {
                **deepcopy(BRIEF), "role": role, "independent_reading": bool(deps[key]),
                "submit": ["python", "-m", "giza", "--local", str(local),
                           "submit", key, agent, "<lease>", "<draft.json>"]}})
            active[key] = agent
            busy_roles.add(role)
            free.remove(agent)
        ready, slots = [], {}
        for key in ranked:
            role = rows[key]["role"]
            if key in active or key in blocked or key in outcomes:
                continue
            if role in busy_roles:
                blocked[key] = "role_occupied"
                continue
            ready.append(key)
            slots.setdefault(role, []).append(key)
        return {"schema": "giza.dispatch/v1", "ready": ready, "slots": slots,
                "active": active, "assignments": assignments, "blocked": blocked,
                "review": [k for k in ranked if k in outcomes], "outcomes": outcomes,
                "priority": {k: PRIORITY.get(k, 0) for k in ranked},
                "requires": {k: list(v) for k, v in deps.items() if v},
                "publish": False, "geometry_authority": False}


def start(local, workers=(), vera=None):
    """Resume the reviewed checkout. A wrong model or stale answer never consumes a lease."""
    from .model import ROOT, sync
    from .study import verify
    from .stones import report
    from . import north, nfc, baselines, corridor, globe, world, passage, upper, scales
    snapshot = load(ROOT / "data/checkpoint.v1.json")
    model = ROOT / "models/GIZA-07.blend"
    previous_upper = ROOT / "models/GIZA-06.blend"
    require(snapshot["upper_model"]["model"] == previous_upper.relative_to(ROOT).as_posix()
            and work.file_hash(previous_upper) == snapshot["upper_model"]["sha256"],
            "Upper model differs from checkpoint")
    previous_passage = ROOT / "models/GIZA-05.blend"
    require(snapshot["passage_model"]["model"] == previous_passage.relative_to(ROOT).as_posix()
            and work.file_hash(previous_passage) == snapshot["passage_model"]["sha256"],
            "Passage model differs from checkpoint")
    previous_world = ROOT / "models/GIZA-04.blend"
    require(snapshot["world_model"]["model"] == previous_world.relative_to(ROOT).as_posix()
            and work.file_hash(previous_world) == snapshot["world_model"]["sha256"],
            "World model differs from checkpoint")
    previous_north = ROOT / "models/GIZA-03.blend"
    field = ROOT / "models/GIZA-02.blend"
    previous = ROOT / "models/GIZA-01.blend"
    require(snapshot.get("schema") == "giza.checkpoint/v1"
            and snapshot["authority"] == "study_only"
            and snapshot["model"] == model.relative_to(ROOT).as_posix()
            and work.file_hash(model) == snapshot["sha256"], "Model differs from checkpoint")
    require(snapshot["previous_model"]["model"] == previous.relative_to(ROOT).as_posix()
            and work.file_hash(previous) == snapshot["previous_model"]["sha256"],
            "Previous study differs from checkpoint")
    require(report()["source_sha256"] == snapshot["stone_sha256"],
            "Check the field study before dispatch")
    require(snapshot["field_model"]["model"] == field.relative_to(ROOT).as_posix()
            and work.file_hash(field) == snapshot["field_model"]["sha256"],
            "Field model differs from checkpoint")
    require(snapshot["north_model"]["model"] == previous_north.relative_to(ROOT).as_posix()
            and work.file_hash(previous_north) == snapshot["north_model"]["sha256"],
            "North model differs from checkpoint")
    for key,module in (("north",north),("nfc",nfc),("baselines",baselines),
                       ("globe",globe),("corridor",corridor),("world",world),("passage",passage),
                       ("upper",upper),("scales",scales)):
        require(module.report()["source_sha256"] == snapshot[key+"_sha256"],
                "Review the changed register: "+key)
    study = verify()
    require(study["model_source"] == snapshot["study_sha256"]
            and study["roof_source"] == snapshot["profiles_sha256"], "Review the changed inputs")
    peer = sync(vera) if vera is not None else None
    catalogue = work.tasks()
    closed = set()
    for entry in snapshot["reviewed_tasks"]:
        key = entry["id"]
        require(key in catalogue and key not in closed and entry["decision"]
                and entry["locator"], "Missing or duplicate review")
        closed.add(key)
    for child, parents in NEEDS.items():
        require(child in closed or not closed.intersection(parents),
                "Archive dependent tasks together and version any remaining question")
    batch = orchestrate(local, workers, completed=closed)
    return {**batch, "checkpoint": snapshot, "vera": peer,
            "next_questions": [catalogue[k] for k in batch["ready"]],
            "review_first": [k for k in batch["review"]
                             if batch["outcomes"][k] in ("conflict","unknown")]}
