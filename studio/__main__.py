"""Командная строка студии.

  python -m studio render   episodes/ep001_dom [--scene s01 s02] [--final] [--portrait] [--force]
  python -m studio assemble episodes/ep001_dom [--final] [--portrait] [--music assets/music/x.mp3]
  python -m studio script   episodes/ep001_dom     # текст диктора для записи озвучки
  python -m studio frame    episodes/ep001_dom --scene s01 --at 3.5   # кадр-превью PNG
"""
import argparse
import subprocess

from .episode import Episode
from .render import render_episode, out_dir, ROOT
from .assemble import assemble


def main():
    ap = argparse.ArgumentParser(prog="studio")
    ap.add_argument("cmd", choices=["render", "assemble", "script", "frame"])
    ap.add_argument("episode")
    ap.add_argument("--scene", nargs="*")
    ap.add_argument("--final", action="store_true", help="финальное качество 1080p (иначе превью 540p)")
    ap.add_argument("--portrait", action="store_true", help="вертикальный формат 9:16")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--music")
    ap.add_argument("--at", type=float, default=0.0)
    a = ap.parse_args()
    ep = Episode(a.episode)
    fmt = "portrait" if a.portrait else "landscape"
    q = "final" if a.final else "preview"
    if a.cmd == "render":
        render_episode(ep, a.scene, fmt, q, a.force, a.jobs)
    elif a.cmd == "assemble":
        assemble(ep, fmt, q, music=a.music)
    elif a.cmd == "script":
        print(ep.full_text())
    elif a.cmd == "frame":
        sid = a.scene[0]
        src = out_dir(ep, fmt, q) / f"{sid}.mp4"
        dst = out_dir(ep, fmt, q) / f"{sid}_{a.at:.1f}s.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a.at), "-i", str(src),
                        "-frames:v", "1", str(dst)], check=True)
        print(dst)


if __name__ == "__main__":
    main()
