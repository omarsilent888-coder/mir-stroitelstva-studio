"""Монтаж: склейка сцен, расстановка озвучки по таймингам, музыка с приглушением, экспорт MP4."""
import json
import subprocess
from pathlib import Path

from .episode import Episode
from .render import out_dir, ROOT


def _run(cmd, log):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg: " + r.stderr[-3000:])


def assemble(ep: Episode, fmt="landscape", quality="preview", music=None, music_db=-20, log=print):
    od = out_dir(ep, fmt, quality)
    ids = [s["id"] for s in ep.scenes]
    missing = [i for i in ids if not (od / f"{i}.mp4").exists()]
    if missing:
        raise SystemExit(f"Сначала отрендерите сцены: {', '.join(missing)}")

    # 1) склейка видео без перекодирования
    lst = od / "_concat.txt"
    lst.write_text("".join(f"file '{(od / f'{i}.mp4').as_posix()}'\n" for i in ids))
    video = od / "_video.mp4"
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(video)], log)

    # 2) озвучка: каждый клип ставится в своё абсолютное время
    clips, offset = [], 0.0
    for i in ids:
        t = json.loads((od / f"{i}.timing.json").read_text(encoding="utf-8"))
        for b in t["beats"]:
            if b.get("audio"):
                clips.append((b["audio"], offset + b["start"]))
        offset += t["duration"]
    total = offset

    inputs, filters, labels = ["-i", str(video)], [], []
    for n, (path, start) in enumerate(clips, start=1):
        inputs += ["-i", path]
        ms = int(start * 1000)
        filters.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{n}]")
        labels.append(f"[v{n}]")
    out = ROOT / "build" / ep.id / f"{ep.id}_{fmt}_{quality}.mp4"
    next_in = len(clips) + 1
    if clips:
        filters.append(f"{''.join(labels)}amix=inputs={len(clips)}:normalize=0,apad=whole_dur={total:.3f}[voice]")
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        filters.append(f"[{next_in}:a]aresample=48000,aformat=channel_layouts=stereo,volume={music_db}dB,"
                       f"atrim=0:{total:.3f},afade=t=out:st={max(0, total - 2):.3f}:d=2[mus]")
        if clips:
            # приглушение музыки под голосом (sidechain)
            filters.append("[voice]asplit[vo][sc]")
            filters.append("[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck]")
            filters.append("[vo][duck]amix=inputs=2:normalize=0[aout]")
        else:
            filters.append("[mus]anull[aout]")
    elif clips:
        filters.append("[voice]anull[aout]")
    else:
        filters.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total:.3f}[aout]")

    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filters),
           "-map", "0:v", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "slow" if quality == "final" else "veryfast",
           "-crf", "18" if quality == "final" else "23", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out)]
    log(f"[монтаж] {len(ids)} сцен, {len(clips)} аудиоклипов, {total:.1f} c")
    _run(cmd, log)
    log(f"[экспорт] {out.relative_to(ROOT)}")
    return out
