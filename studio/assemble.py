"""Монтаж: склейка сцен, расстановка озвучки по таймингам, музыка с приглушением, экспорт MP4."""
import json
import subprocess
from pathlib import Path

from .episode import Episode
from . import sfx as sfxlib
from .render import out_dir, ROOT


def _run(cmd, log):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg: " + r.stderr[-3000:])


def assemble(ep: Episode, fmt="landscape", quality="preview", music=None, music_db=-20, sfx_db=-9, scenes=None, suffix="", log=print):
    od = out_dir(ep, fmt, quality)
    ids = [s["id"] for s in ep.scenes if not scenes or s["id"] in scenes]
    missing = [i for i in ids if not (od / f"{i}.mp4").exists()]
    if missing:
        raise SystemExit(f"Сначала отрендерите сцены: {', '.join(missing)}")

    # 1) склейка видео без перекодирования
    lst = od / "_concat.txt"
    lst.write_text("".join(f"file '{(od / f'{i}.mp4').as_posix()}'\n" for i in ids))
    video = od / "_video.mp4"
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(video)], log)

    # 2) озвучка: каждый клип ставится в своё абсолютное время
    clips, effects, offset = [], [], 0.0
    for i in ids:
        t = json.loads((od / f"{i}.timing.json").read_text(encoding="utf-8"))
        for b in t["beats"]:
            if b.get("audio"):
                clips.append((b["audio"], offset + b["start"]))
        for e in t.get("sfx", []):
            effects.append((e, max(0.0, offset + e["t"])))
        offset += t["duration"]
    total = offset

    inputs, filters, labels = ["-i", str(video)], [], []
    for n, (path, start) in enumerate(clips, start=1):
        inputs += ["-i", path]
        ms = int(start * 1000)
        filters.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{n}]")
        labels.append(f"[v{n}]")
    out = ROOT / "build" / ep.id / f"{ep.id}_{fmt}_{quality}{suffix}.mp4"
    next_in = len(clips) + 1
    if clips:
        filters.append(f"{''.join(labels)}amix=inputs={len(clips)}:normalize=0,apad=whole_dur={total:.3f}[voice]")

    # звуковые эффекты: каждый файл один раз на входе, копии расходятся через asplit
    if effects:
        names = sorted({e["name"] for e, _ in effects})
        fx_labels = []
        for name in names:
            uses = [(e, st) for e, st in effects if e["name"] == name]
            inputs += ["-i", str(sfxlib.path(name))]
            idx = next_in; next_in += 1
            outs = "".join(f"[{name}{k}]" for k in range(len(uses)))
            filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(uses)}{outs}" if len(uses) > 1
                           else f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo{outs}")
            for k, (e, st) in enumerate(uses):
                ms = int(st * 1000)
                chain = f"[{name}{k}]"
                if e.get("dur"):
                    d = float(e["dur"])
                    chain += f"atrim=0:{d:.3f},afade=t=out:st={max(0, d - 0.4):.3f}:d=0.4,"
                chain += f"volume={sfx_db + float(e.get('gain_db') or 0)}dB,adelay={ms}|{ms}[fx{name}{k}]"
                filters.append(chain)
                fx_labels.append(f"[fx{name}{k}]")
        filters.append(f"{''.join(fx_labels)}amix=inputs={len(fx_labels)}:normalize=0,apad=whole_dur={total:.3f}[fxbus]")
        if clips:
            filters.append("[voice][fxbus]amix=inputs=2:normalize=0[voice2]")
        else:
            filters.append("[fxbus]anull[voice2]")
        clips_or_fx = True
        voice_label = "[voice2]"
    else:
        clips_or_fx = bool(clips)
        voice_label = "[voice]"
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        filters.append(f"[{next_in}:a]aresample=48000,aformat=channel_layouts=stereo,volume={music_db}dB,"
                       f"atrim=0:{total:.3f},afade=t=out:st={max(0, total - 2):.3f}:d=2[mus]")
        if clips_or_fx:
            # приглушение музыки под голосом (sidechain)
            filters.append(f"{voice_label}asplit[vo][sc]")
            filters.append("[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck]")
            filters.append("[vo][duck]amix=inputs=2:normalize=0[aout]")
        else:
            filters.append("[mus]anull[aout]")
    elif clips_or_fx:
        filters.append(f"{voice_label}anull[aout]")
    else:
        filters.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total:.3f}[aout]")

    filters.append("[aout]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[afinal]")  # громкость по стандарту YouTube
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filters),
           "-map", "0:v", "-map", "[afinal]",
           "-c:v", "libx264", "-preset", "slow" if quality == "final" else "veryfast",
           "-crf", "18" if quality == "final" else "23", "-pix_fmt", "yuv420p", "-r", "30",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out)]
    log(f"[монтаж] {len(ids)} сцен, {len(clips)} аудиоклипов, {len(effects)} звуков, {total:.1f} c")
    _run(cmd, log)
    log(f"[экспорт] {out.relative_to(ROOT)}")
    return out
