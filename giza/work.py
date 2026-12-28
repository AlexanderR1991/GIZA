"""A local SQLite queue. Workers get leases and can only append drafts."""
from contextlib import contextmanager, closing, nullcontext
import hashlib
from pathlib import Path
import re
import secrets
import sqlite3
import time

from .intake import RIGHTS
from .model import ROOT, LEDGER, FAMILY, digest, encode, load, require

TASKS = ROOT / "data/tasks.json"
HEX = re.compile(r"[0-9a-f]{64}")
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")


def tasks():
    work = load(TASKS)
    require(work["schema"] == "giza.tasks/v1", "Task format changed")
    result = {}
    for task in work["tasks"]:
        key = task["id"]
        require(key not in result and LABEL.fullmatch(key), "Task ID collision")
        result[key] = task
    return result


def file_hash(path):
    require(not path.is_symlink() and path.is_file(), "Missing or linked evidence file")
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def origin(ref, vault):
    if ref in ("P92-plateau", "S65-ante"):
        from .scales import BOOK
        return (FAMILY if ref == "P92-plateau" else "smyth-1865"), file_hash(BOOK)
    if ref in ("MLC26", "C25", "P63-upper", "V40"):
        from .upper import BOOK
        family = {"P63-upper": FAMILY, "V40": "vyse-1837"}.get(ref,"inside-great-pyramid-2024")
        return family, file_hash(BOOK)
    if ref in ("P35-floor", "S65-floor"):
        from .passage import BOOK
        family = FAMILY if ref == "P35-floor" else "smyth-1865"
        return family, file_hash(BOOK)
    if ref == "K26-BDE":
        from . import corridor
        return "ScanPyramids-NFC", file_hash(corridor.BOOK)
    if ref in ("P23","K26"):
        from . import north, nfc
        # The 2026 presentation repeats some 2023 results. Group conservatively.
        return "ScanPyramids-NFC", file_hash(north.BOOK if ref=="P23" else nfc.BOOK)
    if ref in ("M26", "E23", "S25", "D15"):
        from .stones import BOOK
        return load(BOOK)["sources"][ref]["campaign"], file_hash(BOOK)
    if ref in ("petrie-study", "smyth-1867"):
        from .study import STUDY
        return (FAMILY if ref == "petrie-study" else "smyth-1865"), file_hash(STUDY)
    if ref == "petrie-1883":
        return FAMILY, file_hash(LEDGER)
    require(isinstance(ref, str) and HEX.fullmatch(ref), "Expected intake receipt ID")
    manifest = vault / "records" / (ref + ".json")
    require(file_hash(manifest) == ref, "Intake manifest changed")
    record = load(manifest)
    raw = record["sha256"]
    require(record["schema"] == "giza.intake/v1" and record["rights"] in RIGHTS
            and record["local_only"] is True and record["publish"] is False
            and LABEL.fullmatch(record["origin"]) and HEX.fullmatch(raw), "Invalid receipt")
    require(file_hash(vault / "objects" / raw) == raw, "Original changed")
    binding = vault / "origins" / raw
    require(not binding.is_symlink() and binding.read_bytes() == record["origin"].encode(),
            "Evidence family mismatch")
    if "frame" in record:
        frame = record["frame"]
        derived = vault / "origins" / frame["sha256"]
        require(HEX.fullmatch(frame["sha256"]) and not derived.is_symlink()
                and derived.read_bytes() == record["origin"].encode(), "Changed frame origin")
        require(frame["parent_sha256"] == raw and frame["origin"] == record["origin"]
                and HEX.fullmatch(frame["sha256"])
                and file_hash(vault / "objects" / frame["sha256"]) == frame["sha256"],
                "Frame lineage mismatch")
    return record["origin"], ref


def validate(payload, vault):
    fields = {"observation", "locator", "countercheck", "unknown"}
    require(set(payload) == fields | {"basis", "outcome"}, "Unexpected draft fields")
    for key in fields:
        value = payload[key]
        require(isinstance(value, str) and 1 <= len(value.strip()) <= 2000, f"Bad {key}")
    outcome = payload["outcome"]
    require(outcome in ("observation", "conflict", "unknown"), "Workers cannot approve")
    refs = payload["basis"]
    require(isinstance(refs, list) and len(refs) <= 24 and (refs or outcome == "unknown"),
            "A positive or conflicting observation needs evidence")
    families = {}
    for ref in refs:
        family, stamp = origin(ref, vault)
        families.setdefault(family, set()).add(stamp)
    return {f: sorted(ids) for f, ids in sorted(families.items())}


@contextmanager
def queue(local):
    local = Path(local)
    local.mkdir(mode=0o700, parents=True, exist_ok=True)
    with closing(sqlite3.connect(local / "work.sqlite", timeout=10)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS jobs (
            task TEXT PRIMARY KEY, specification TEXT NOT NULL, owner TEXT,
            token TEXT, expires INTEGER, draft TEXT, receipt TEXT UNIQUE)""")
        db.execute("""CREATE TABLE IF NOT EXISTS history (
            seq INTEGER PRIMARY KEY, task TEXT, at INTEGER, event TEXT, worker TEXT,
            receipt TEXT)""")
        yield db


def run(local, command, key=None, agent=None, token=None, payload=None, now=None, *, _db=None):
    catalogue = tasks()
    if command != "status":
        require(key in catalogue, "Unknown task")
    # A dispatch batch holds one BEGIN IMMEDIATE across status, read and claim.
    with (queue(local) if _db is None else nullcontext(_db)) as db:
        clock = int(time.time()) if now is None else now
        for task, description in catalogue.items():
            stamp = digest(encode(description))
            db.execute("INSERT OR IGNORE INTO jobs(task, specification) VALUES (?,?)", (task, stamp))
            row = db.execute("SELECT specification FROM jobs WHERE task=?", (task,)).fetchone()
            require(row[0] == stamp, "Changed task. Preserve the old ID and add a new version.")
        if command == "status":
            rows = db.execute("SELECT task,owner,expires,receipt FROM jobs ORDER BY task")
            return [{"id": t, "role": catalogue[t]["role"],
                     "state": "draft" if r else "claimed" if e and e > clock else "open",
                     "owner": who if r or (e and e > clock) else None, "receipt": r}
                    for t, who, e, r in rows]
        owner, active, expires, draft, existing = db.execute(
            "SELECT owner,token,expires,draft,receipt FROM jobs WHERE task=?", (key,)).fetchone()
        if command == "read":
            require(draft is not None, "No draft")
            import json
            data = json.loads(draft)
            require(digest(encode(data)) == existing, "Draft checksum mismatch")
            require(validate(data["payload"], Path(local) / "vault") == data["families"],
                    "Source revision changed")
            return data
        require(agent and LABEL.fullmatch(agent), "Invalid worker ID")
        require(not draft, "Immutable draft. Use a new task for a correction.")
        if command == "claim":
            require(not expires or expires <= clock, "Task already leased")
            lease = secrets.token_hex(16)
            db.execute("UPDATE jobs SET owner=?, token=?, expires=? WHERE task=?",
                       (agent, lease, clock + 1800, key))
            result = {"task": catalogue[key], "lease": lease, "until": clock + 1800}
            receipt = None
        else:
            require(command == "submit" and active and expires > clock and
                    owner == agent and token == active, "Invalid or expired lease")
            data = {"schema": "giza.draft/v1", "task": catalogue[key], "agent": agent,
                    "payload": payload, "families": validate(payload, Path(local) / "vault"),
                    "state": "awaiting_review", "publish": False, "time": clock}
            body = encode(data)
            receipt = digest(body)
            db.execute("UPDATE jobs SET token=NULL, draft=?, receipt=? WHERE task=?",
                       (body.decode(), receipt, key))
            result = {"receipt": receipt, "families": len(data["families"]),
                      "state": "awaiting_review"}
        db.execute("INSERT INTO history(task,at,event,worker,receipt) VALUES (?,?,?,?,?)",
                   (key, clock, command, agent, receipt))
        return result
