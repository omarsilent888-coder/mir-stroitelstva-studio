"""Рендер сцен с кэшированием: перерендеривается только то, что изменилось."""
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .episode import Episode, FORMATS

ROOT = Path(__file__).resolve().parent.parent
QUALITY = {"preview": 0.5, "final": 1.0}   # множитель разрешения
FPS = 30


def _lib_hash():
    h = hashlib.sha1()
    for p in sorted((ROOT / "studio").rglob("*.py")):
        h.update(p.read_bytes())
    return h.hexdigest()


def out_dir(ep: Episode, fmt, quality):
    return ROOT / "build" / ep.id / fmt / quality


def _scene_source(path: Path, cls: str) -> str:
    """Код, от которого зависит сцена: общий код модуля + сам класс сцены.
    Правка одной сцены не заставляет перерендеривать остальные."""
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    parts = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name != cls and any(
                getattr(b, "id", "") == "StudioScene" or getattr(b, "attr", "") == "StudioScene" for b in node.bases):
            continue  # другие сцены-«листья» не влияют
        parts.append(ast.get_source_segment(src, node) or "")
    return "\n".join(parts)


def scene_key(ep, spec, fmt, quality, lib_hash):
    h = hashlib.sha1()
    h.update(_scene_source(ep.scenes_file, spec["class"]).encode())
    h.update(lib_hash.encode())
    clean = {k: v for k, v in spec.items()}
    h.update(json.dumps(clean, sort_keys=True, ensure_ascii=False).encode())
    h.update(f"{fmt}|{quality}|{FPS}".encode())
    return h.hexdigest()


def render_scene(ep: Episode, sid, fmt="landscape", quality="preview", force=False, lib_hash=None, log=print):
    spec = ep.resolve_scene(sid)
    lib_hash = lib_hash or _lib_hash()
    key = scene_key(ep, spec, fmt, quality, lib_hash)
    od = out_dir(ep, fmt, quality); od.mkdir(parents=True, exist_ok=True)
    mp4, kfile, timing = od / f"{sid}.mp4", od / f"{sid}.key", od / f"{sid}.timing.json"
    if not force and mp4.exists() and kfile.exists() and kfile.read_text() == key:
        log(f"[кэш] {sid} не изменилась — пропускаю")
        return mp4
    w, h = FORMATS[fmt]
    k = QUALITY[quality]
    w, h = int(w * k) // 2 * 2, int(h * k) // 2 * 2
    with tempfile.TemporaryDirectory(prefix=f"render_{sid}_") as tmp:
        spec_file = Path(tmp) / "spec.json"
        spec_file.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        env = dict(os.environ, STUDIO_SCENE_SPEC=str(spec_file), STUDIO_TIMING_OUT=str(timing),
                   PYTHONPATH=str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", ""))
        cmd = [sys.executable, "-m", "manim", "render", str(ep.scenes_file), spec["class"],
               "-r", f"{w},{h}", "--fps", str(FPS), "--media_dir", tmp,
               "--disable_caching", "--progress_bar", "none", "-v", "WARNING", "-o", sid]
        log(f"[рендер] {sid} ({fmt}, {quality}, {w}x{h})")
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"Ошибка рендера сцены {sid}:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
        produced = list(Path(tmp).rglob(f"{sid}.mp4"))
        if not produced:
            raise RuntimeError(f"Manim не создал файл для {sid}:\n{r.stderr[-2000:]}")
        shutil.move(str(produced[0]), mp4)
    kfile.write_text(key)
    log(f"[готово] {mp4.relative_to(ROOT)}")
    return mp4


def render_episode(ep: Episode, scenes=None, fmt="landscape", quality="preview", force=False, jobs=2, log=print):
    ids = scenes or [s["id"] for s in ep.scenes]
    lib = _lib_hash()
    errors = {}

    def one(sid):
        try:
            return render_scene(ep, sid, fmt, quality, force, lib, log)
        except Exception as e:  # одна упавшая сцена не останавливает остальные
            errors[sid] = e
            log(f"[ошибка] {sid}: {str(e).splitlines()[0]}")

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(one, ids))
    if errors:
        for sid, e in errors.items():
            log(f"\n=== {sid} ===\n{e}")
        raise SystemExit(f"Не удалось отрендерить сцены: {', '.join(errors)}")
