"""Render the passage or the orbit to a silent H.264 preview in build/."""
from pathlib import Path
import sys
import bpy

out = Path(__file__).resolve().parents[1]/"build"
out.mkdir(exist_ok=True)
orbit = "--orbit" in sys.argv
plateau = "--plateau" in sys.argv
assert not (plateau and orbit)
version = "07" if plateau else "06" if orbit else "05"
s = bpy.data.scenes["25 · Das Plateau" if plateau else "22 · Über der Königskammer" if orbit else "21 · Kamerafahrt im Gang"]
assert s.frame_start == 1 and s.frame_end == (361 if orbit or plateau else 601) and s.render.fps == 24
assert not s["Freigabe 3D-Befund"] and not s.sequence_editor
s.cycles.samples = 4
if plateau:
    # The last key duplicates frame 1. Exclude it for a seamless 15-second loop.
    s.frame_end = 360
s.render.resolution_percentage = 50 if plateau else 60
s.render.image_settings.file_format = "FFMPEG"
s.render.ffmpeg.format = "MPEG4"
s.render.ffmpeg.codec = "H264"
s.render.ffmpeg.audio_codec = "NONE"
s.render.ffmpeg.constant_rate_factor = "LOW" if plateau else "MEDIUM"
s.render.ffmpeg.ffmpeg_preset = "BEST" if plateau else "GOOD"
s.render.use_file_extension = False
s.render.filepath = str(out/f"GIZA-{version}.mp4")
bpy.ops.render.render(animation=True,scene=s.name)
movie = out/f"GIZA-{version}.mp4"
with movie.open("rb") as f:
    assert f.read(12)[4:8] == b"ftyp" and movie.stat().st_size>10000
print("GIZA", version, movie.name, movie.stat().st_size, "bytes")
