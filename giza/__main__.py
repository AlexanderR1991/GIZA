"""GIZA research workbench. Run from the repository root."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import sqlite3

from .model import build, REPORT, sync, require, load, digest, encode
from .work import run, tasks


def execute(args):
    command = args.command
    if command == "orchestrate":
        from .orchestrate import start
        return start(args.local, args.workers, args.vera)
    if command == "stones":
        from .stones import report
        return report()
    if command == "study":
        from .study import verify
        return verify()
    if command == "sync":
        return sync(args.vera, args.write)
    if command in ("claim", "submit", "read", "status"):
        return run(args.local, command, getattr(args, "task", None),
                   getattr(args, "agent", None), getattr(args, "lease", None),
                   load(args.draft) if command == "submit" else None)
    if command == "tasks":
        return list(tasks().values())
    item = build()
    if command == "beam":
        b = item["beams"][args.number - 1]
        return {"source": item["source"], "beam": b, "unit": item["unit"],
                "visible_delta_mm_modern_convention": str(Decimal(b["delta"]) * Decimal("2.54")),
                "uncertainty": None, "geometry_authority": False}
    content = encode(item)
    if command == "build":
        require(not REPORT.is_symlink(), "Refusing symbolic output")
        REPORT.write_bytes(content)
    require(content == REPORT.read_bytes(), "Stale profile. Build and inspect before release.")
    return {"schema": item["schema"], "beams": len(item["beams"]), "origins": 1,
            "known_3d_solids": 0, "sha256": digest(content), "tasks": len(tasks())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, default=Path(".local"))
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "build", "tasks", "status", "study", "stones"):
        commands.add_parser(name)
    commands.add_parser("beam").add_argument("number", choices=range(1, 10), type=int)
    team = commands.add_parser("orchestrate", help="Plan or lease the next research batch")
    team.add_argument("--vera", type=Path, help="Check a local Vera peer before dispatch")
    team.add_argument("workers", nargs="*", help="Unique available local worker IDs")
    bridge = commands.add_parser("sync", help="Compare with a local Vera checkout")
    bridge.add_argument("vera", type=Path)
    bridge.add_argument("--write", action="store_true", help="Update the single reviewed snapshot")
    for name in ("claim", "submit", "read"):
        job = commands.add_parser(name)
        job.add_argument("task")
        if name != "read":
            job.add_argument("agent")
        if name == "submit":
            job.add_argument("lease")
            job.add_argument("draft", type=Path)
    try:
        print(json.dumps(execute(parser.parse_args()), indent=2, ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
