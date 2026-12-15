"""Подгрузка модуля сцен другого выпуска (чтобы Shorts переиспользовали его рисунки)."""
import importlib.util
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent / "episodes"
_cache = {}


def episode_module(ep_id):
    if ep_id not in _cache:
        spec = importlib.util.spec_from_file_location(f"{ep_id}_scenes", _ROOT / ep_id / "scenes.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _cache[ep_id] = mod
    return _cache[ep_id]
