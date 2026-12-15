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

import numpy as np
from manim import MovingCameraScene, config, rate_functions, Rectangle, FadeOut, WHITE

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
        self._use_words = bool(data.get("words"))
        self.words = data.get("words") or self._estimate_words()

    def _estimate_words(self):
        """Без разметки — время слова оценивается по его положению в тексте."""
        import re
        out, total = [], max(1, len(self.text))
        for m in re.finditer(r"[\w«»\-]+", self.text):
            out.append({"w": m.group().strip("«»"), "t": self.speech * m.start() / total, "d": 0.3})
        return out

    def cue(self, word, nth=1, end=False):
        """Секунда от начала бита, когда диктор произносит слово (по началу слова, без учёта регистра;
        достаточно начала слова: cue("кирпич") найдёт «кирпича»). nth — какое по счёту вхождение.
        end=True — момент окончания слова."""
        w0 = word.lower().replace("ё", "е")
        k = 0
        for w in self.words:
            token = w["w"].lower().replace("ё", "е").strip("«»\"'.,!?:;—")
            if token.startswith(w0) or any(part.startswith(w0) for part in token.split("-")[1:]):
                k += 1
                if k == nth:
                    return w["t"] + (w.get("d", 0.3) if end else 0)
        raise KeyError(f"Слово «{word}» (#{nth}) не найдено в бите {self.id}: {self.text}")

    def until(self, word, nth=1, end=False, lead=0.0, minimum=None):
        """Сколько секунд осталось до слова (для run_time анимации, которая должна закончиться на слове).
        lead — закончить чуть раньше слова (сек)."""
        m = (1 / config.frame_rate) if minimum is None else minimum
        return max(m, self.cue(word, nth, end) - lead - self.elapsed())

    def elapsed(self):
        return self.scene.renderer.time - self.start

    def _time_at_frac(self, f):
        """Момент, когда диктор доходит до доли f текста (по времени слов; без разметки — линейно)."""
        if not self.words or not self.text:
            return self.duration * f
        if f >= 1:
            return self.duration * f
        import re
        starts = [m.start() for m in re.finditer(r"[\w«»\-]+", self.text)]
        n = min(len(starts), len(self.words))
        if n < 2:
            return self.duration * f
        pos = f * len(self.text)
        xs = np.array(starts[:n] + [len(self.text)], dtype=float)
        ts = np.array([w["t"] for w in self.words[:n]] + [self.speech], dtype=float)
        return float(np.interp(pos, xs, ts))

    def share(self, frac):
        """Доля бита (в секундах). Доли накапливаются и привязываются к речи: share(0.3) завершится
        примерно тогда, когда диктор прочтёт следующие 30% текста (паузы между фразами учитываются)."""
        if not getattr(self, "_use_words", False):
            return max(1 / config.frame_rate, self.duration * frac)
        self._cum = getattr(self, "_cum", 0.0) + frac
        target = self._time_at_frac(min(self._cum, 0.999))
        return max(1 / config.frame_rate, target - self.elapsed(), self.duration * frac * 0.35)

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
        self._sfx = []
        self._drift = None
        self.is_portrait = config.pixel_height > config.pixel_width

    @contextmanager
    def beat(self, beat_id, **override):
        data = dict(self._beats.get(beat_id, {"id": beat_id}))
        data.update(override)
        b = Beat(self, data)
        self._cur_beat = b
        for cue in getattr(self, "cue_table", {}).get(beat_id, []):   # звуки на словах из таблицы
            if len(cue) > 2 and cue[2]:
                try:
                    self._sfx.append({"name": cue[2], "t": round(b.start + b.cue(cue[0]), 3), "gain_db": 0.0, "dur": None})
                except KeyError:
                    pass
        yield b
        left = b.duration - b.elapsed()
        if left > 1 / config.frame_rate:
            self.wait(left)
        self._timing.append({"id": b.id, "start": round(b.start, 3), "end": round(self.renderer.time, 3),
                             "speech": round(b.speech, 3), "audio": b.audio, "text": b.text})

    def at(self, word, nth=1, end=False, lead=0.0):
        """Подождать (если нужно) до слова диктора в текущем бите: дальше анимация стартует ровно на нём."""
        t = self._cur_beat.until(word, nth, end, lead, minimum=0)
        if t > 1 / config.frame_rate:
            self.wait(t)

    # --- звук ---
    def sfx(self, name, delay=0.0, gain_db=0.0, dur=None):
        """Поставить звуковой эффект (см. studio/sfx.py) в текущий момент сцены (+delay сек).
        dur — обрезать длинный звук (мотор, заливка) с плавным затуханием."""
        self._sfx.append({"name": name, "t": round(self.renderer.time + delay, 3),
                          "gain_db": gain_db, "dur": dur})

    # --- камера ---
    def drift(self, zoom=0.012, pan=(0.0, 0.0)):
        """Постоянное медленное движение камеры (эффект «живого» кадра):
        каждую секунду кадр сужается на zoom (доля) и смещается на pan.
        Во время cam_to/cut дрейф сам приостанавливается и продолжается от нового кадра.
        drift(0) — остановить."""
        frame = self.camera.frame
        if frame not in self.mobjects:
            self.add(frame)          # иначе обновления кадра не вызываются
        if self._drift:
            frame.remove_updater(self._drift)
            self._drift = None
        if not zoom and not any(pan):
            return
        pan = np.array([pan[0], pan[1], 0.0])

        def upd(m, dt):
            m.scale(1 - zoom * dt)
            m.shift(pan * dt)
        self._drift = upd
        frame.add_updater(upd)

    def cut(self, target, width=None, sound="whoosh", flash=False):
        """Монтажная склейка: мгновенная смена плана (без переезда), со звуком."""
        frame = self.camera.frame
        frame.move_to(target.get_center() if hasattr(target, "get_center") else target)
        if width:
            frame.set(width=width)
        if sound:
            self.sfx(sound, delay=-0.18)
        if flash:
            r = Rectangle(width=frame.width * 1.1, height=frame.height * 1.1, stroke_width=0,
                          fill_color=WHITE, fill_opacity=0.55).move_to(frame).set_z_index(999)
            self.add(r)
            self.play(FadeOut(r), run_time=0.25)

    def pin(self, mob):
        """Закрепить объект в кадре (как титр): он следует за камерой и не меняет видимый размер."""
        f = self.camera.frame
        w0 = f.width
        off = (mob.get_center() - f.get_center()) / w0
        h0 = mob.height / w0
        mob.add_updater(lambda m: m.set(height=h0 * f.width).move_to(f.get_center() + off * f.width))
        return mob

    def punch(self, target, width, run_time=0.35, sound="whoosh"):
        """Резкий динамичный наезд к детали (быстрый старт, мягкая остановка)."""
        if sound:
            self.sfx(sound, delay=-0.1)
        return self.cam_to(target, width, run_time=run_time, rate_func=rate_functions.ease_out_expo)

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
                           "beats": self._timing, "sfx": self._sfx}, fh, ensure_ascii=False, indent=2)
