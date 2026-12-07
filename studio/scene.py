"""Базовая сцена студии: синхронизация с озвучкой по «битам» и работа камеры.

Сцена выпуска наследуется от StudioScene и описывает анимацию блоками:

    with self.beat("hook") as b:
        self.play(..., run_time=b.share(0.4))   # 40% длительности бита
        self.play(..., run_time=b.rest())        # всё оставшееся время

Длительность каждого бита берётся из аудиофайла диктора (если загружен),
иначе оценивается по тексту. Поэтому замена озвучки меняет только тайминг
сцены, а код анимации переписывать не нужно — достаточно перерендерить сцену.
После рендера сцена пишет манифест таймингов (*.timing.json), по которому
монтаж расставляет аудио.
"""
import json
import os
from contextlib import contextmanager

from manim import MovingCameraScene, config, rate_functions

from .style import P

CHARS_PER_SEC = 14.0   # средний темп русской дикторской речи (оценка без аудио)
BEAT_PAD = 0.35        # пауза после фразы, сек


class Beat:
    def __init__(self, scene, data):
        self.scene, self.id = scene, data["id"]
        self.text = data.get("text", "")
        self.audio = data.get("audio_abs")
        self.voice = float(data.get("audio_duration") or 0) or None
        est = len(self.text) / CHARS_PER_SEC if self.text else float(data.get("duration", 2.0))
        self.speech = self.voice or est
        self.duration = max(float(data.get("min_duration", 0)), self.speech + float(data.get("pad", BEAT_PAD)))
        self.start = scene.renderer.time

    def elapsed(self):
        return self.scene.renderer.time - self.start

    def share(self, frac):
        """Доля полной длительности бита (в секундах)."""
        return max(1 / config.frame_rate, self.duration * frac)

    def rest(self, minimum=0.2):
        """Всё время, оставшееся до конца бита."""
        return max(minimum, self.duration - self.elapsed())


class StudioScene(MovingCameraScene):
    """Базовый класс для всех сцен выпусков."""

    BG = P.SKY_BOTTOM

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        spec_path = os.environ.get("STUDIO_SCENE_SPEC")
        self.spec = json.load(open(spec_path, encoding="utf-8")) if spec_path else {"beats": []}
        self._beats = {b["id"]: b for b in self.spec.get("beats", [])}
        self._timing = []
        self.is_portrait = config.pixel_height > config.pixel_width

    @contextmanager
    def beat(self, beat_id, **override):
        data = dict(self._beats.get(beat_id, {"id": beat_id}))
        data.update(override)
        b = Beat(self, data)
        yield b
        left = b.duration - b.elapsed()
        if left > 1 / config.frame_rate:
            self.wait(left)
        self._timing.append({"id": b.id, "start": round(b.start, 3), "end": round(self.renderer.time, 3),
                             "speech": round(b.speech, 3), "audio": b.audio, "text": b.text})

    # --- камера ---
    def cam_to(self, target, width=None, run_time=1.5, rate_func=rate_functions.ease_in_out_cubic):
        """Плавный переезд/зум камеры к точке или объекту. width — ширина кадра в единицах сцены."""
        anim = self.camera.frame.animate(run_time=run_time, rate_func=rate_func).move_to(target)
        if width:
            anim = anim.set(width=width)
        return anim

    def tear_down(self):
        super().tear_down()
        out = os.environ.get("STUDIO_TIMING_OUT")
        if out:
            with open(out, "w", encoding="utf-8") as fh:
                json.dump({"scene": self.spec.get("id"), "duration": round(self.renderer.time, 3),
                           "beats": self._timing}, fh, ensure_ascii=False, indent=2)
