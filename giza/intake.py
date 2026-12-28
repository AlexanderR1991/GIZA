"""Private, content-addressed intake. Neither a downloader nor a model writer."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

RIGHTS = ("own", "permission", "license", "public-domain")
SIGNATURES = {
    ".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff",
    ".webp": b"RIFF", ".pdf": b"%PDF-", ".webm": b"\x1aE\xdf\xa3", ".mkv": b"\x1aE\xdf\xa3",
}
DEMUX = {".mp4": "mov", ".mov": "mov", ".mkv": "matroska", ".webm": "matroska"}


def _digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _store(source, target):
    """Same-volume hard link publishes a complete file without replacing one."""
    if os.name == "posix":
        source.chmod(0o600)
    try:
        os.link(source, target)
    except FileExistsError:
        if target.is_symlink() or not target.is_file() or _digest(target) != _digest(source):
            raise ValueError("Abweichende Datei oder Verknüpfung im lokalen Bestand.")


def _kind(path, suffix):
    with path.open("rb") as data:
        magic = data.read(16)
    if not magic:
        raise ValueError("Leere Quelle.")
    if suffix in (".md", ".txt"):
        return "text"
    if suffix in (".mov", ".mp4"):
        if magic[4:8] not in (b"ftyp", b"moov", b"mdat", b"wide"):
            raise ValueError("Unbekannter Videocontainer.")
    elif suffix not in SIGNATURES or not magic.startswith(SIGNATURES[suffix]):
        raise ValueError("Unbekannte oder unpassende Dateisignatur.")
    if suffix == ".webp" and magic[8:12] != b"WEBP":
        raise ValueError("WEBP-Signatur fehlt.")
    return "video" if suffix in DEMUX else ("pdf" if suffix == ".pdf" else "image")


def _text(path, lines):
    selected = hashlib.sha256()
    start, end = 1, None
    if lines is not None:
        if not re.fullmatch(r"[1-9][0-9]{0,8}:[1-9][0-9]{0,8}", lines):
            raise ValueError("Zeilen als START:ENDE angeben, ab 1 und einschließlich Ende.")
        start, end = map(int, lines.split(":"))
    count = 0
    with path.open(encoding="utf-8-sig", newline=None) as stream:
        for count, line in enumerate(stream, 1):
            if "\0" in line:
                raise ValueError("Nullbyte im Text.")
            if end is not None and start <= count <= end:
                selected.update(line.encode("utf-8"))
    if not count or (end is not None and not start <= end <= count):
        raise ValueError("Zeilenbereich fehlt im Text.")
    if end is None:
        return {"lines": count}
    return {"lines": count, "locator": {"first": start, "last": end,
                                        "utf8_lf_sha256": selected.hexdigest()}}


def _video(path, suffix, at, frame):
    # Force a known local demuxer. Playlists, URLs and external tracks are excluded.
    args = ["-protocol_whitelist", "file", "-f", DEMUX[suffix]]
    if DEMUX[suffix] == "mov":
        args += ["-enable_drefs", "0", "-use_absolute_path", "0"]
    result = {"probe": None}
    if shutil.which("ffprobe"):
        probe = subprocess.run(
            ["ffprobe", "-v", "error", *args, "-select_streams", "V:0", "-show_entries",
             "stream=codec_name,width,height,time_base", "-of", "json", str(path)],
            capture_output=True, check=True, timeout=30)
        streams = json.loads(probe.stdout).get("streams", [])
        if not streams:
            raise ValueError("Keine Videospur gefunden.")
        result["probe"] = streams[0]
    if at is None:
        return result
    if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,6})?", at):
        raise ValueError("Zeitpunkt in nichtnegativen Sekunden mit Dezimalpunkt angeben.")
    if not shutil.which("ffmpeg"):
        raise ValueError("Für einen Bildauszug wird FFmpeg benötigt.")
    # Decode from the start. Never assume a fixed frame rate or invent a PTS.
    filters = rf"setpts=PTS-STARTPTS,select=gte(t\,{at}),showinfo"
    with tempfile.TemporaryFile(dir=path.parent) as log:
        subprocess.run(
            ["ffmpeg", "-nostdin", "-nostats", "-loglevel", "info", *args,
             "-noautorotate", "-i", str(path), "-map", "0:V:0", "-map_metadata", "-1",
             "-an", "-sn", "-dn", "-vf", filters, "-frames:v", "1",
             "-threads:v", "1", "-f", "image2", "-update", "1", str(frame)],
            stdout=subprocess.DEVNULL, stderr=log, check=True, timeout=300)
        log.seek(0)
        info = log.read(131072).decode(errors="replace")
    rate = re.search(r"(?m)^\[Parsed_showinfo_[^\n]*config in time_base:\s*(\d+)/(\d+)", info)
    pts = re.search(r"(?m)^\[Parsed_showinfo_[^\n]*n:\s*0\s+pts:\s*(-?\d+)", info)
    version = re.search(r"^ffmpeg version (\S+)", info)
    if not (frame.is_file() and rate and pts and version and int(rate[1]) > 0 and int(rate[2]) > 0):
        raise ValueError("Kein eindeutig datierbares Einzelbild an dieser Stelle.")
    result["locator"] = {"requested_s": at, "reference": "first_decoded_frame",
                         "pts": int(pts[1]), "time_base": [int(rate[1]), int(rate[2])]}
    result["frame"] = {"sha256": _digest(frame), "format": "png", "bytes": frame.stat().st_size,
                       "ffmpeg": version[1]}
    return result


def ingest(path, *, source, origin, rights, vault=".local/vault", lines=None, at=None, page=None):
    """Return a receipt. Raw data and local selector metadata stay in the vault."""
    if rights not in RIGHTS:
        raise ValueError("Nutzungsgrund angeben.")
    for name in (source, origin):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", name):
            raise ValueError("Kurze, pseudonyme Kennungen ohne Pfad oder URL verwenden.")
    path, vault = Path(path), Path(vault)
    if path.is_symlink() or not path.is_file():
        raise ValueError("Reguläre lokale Datei erforderlich.")
    for folder in (vault, vault / "objects", vault / "records", vault / "origins"):
        if folder.is_symlink():
            raise ValueError("Keine symbolischen Verknüpfungen im Archiv.")
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=vault) as tmp:
        stage = Path(tmp)
        raw, frame = stage / "raw", stage / "frame.png"
        with path.open("rb") as src, raw.open("xb") as dest:
            shutil.copyfileobj(src, dest, length=1024 * 1024)
        suffix = path.suffix.lower()
        kind = _kind(raw, suffix)
        for selector, expected in ((lines, "text"), (at, "video"), (page, "pdf")):
            if selector is not None and kind != expected:
                raise ValueError("Fundstelle und Dateityp passen nicht zusammen.")
        digest = _digest(raw)
        record = {"schema": "giza.intake/v1", "source": source, "origin": origin,
                  "rights": rights, "local_only": True, "publish": False,
                  "kind": kind, "sha256": digest, "bytes": raw.stat().st_size}
        if kind == "text":
            record.update(_text(raw, lines))
        elif kind == "pdf" and page is not None:
            if type(page) is not int or page < 1:
                raise ValueError("PDF-Seitennummern beginnen bei 1.")
            record["locator"] = {"file_page": page, "verified": False}
        elif kind == "video":
            record.update(_video(raw, suffix, at, frame))
            if "frame" in record:
                record["frame"].update(parent_sha256=digest, origin=origin)

        # Relabelling the same original must not produce another evidence family.
        binding = stage / "origin"
        binding.write_bytes(origin.encode("ascii"))
        _store(binding, vault / "origins" / digest)
        _store(raw, vault / "objects" / digest)
        if "frame" in record:
            _store(binding, vault / "origins" / record["frame"]["sha256"])
            _store(frame, vault / "objects" / record["frame"]["sha256"])
        manifest = stage / "record"
        manifest.write_bytes((json.dumps(record, sort_keys=True, indent=2) + "\n").encode())
        receipt = _digest(manifest)
        _store(manifest, vault / "records" / (receipt + ".json"))
        return {"record_sha256": receipt, **record}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--vault", type=Path, default=Path(".local/vault"))
    parser.add_argument("--source", required=True, help="Pseudonyme Quellen-ID")
    parser.add_argument("--origin", required=True, help="Gemeinsame Aufnahme- oder Messreihe")
    parser.add_argument("--rights", required=True, choices=RIGHTS)
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument("--lines", metavar="N:M")
    selector.add_argument("--page", type=int)
    selector.add_argument("--at", metavar="SECONDS")
    args = parser.parse_args()
    try:
        print(json.dumps(ingest(**vars(args)), sort_keys=True))
    except (OSError, UnicodeError, subprocess.SubprocessError, json.JSONDecodeError):
        parser.error("Datei, UTF-8-Kodierung, Archivzugriff oder Medienwerkzeug prüfen.")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
