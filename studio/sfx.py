"""Библиотека звуковых эффектов, синтезированных кодом.

Все звуки генерируются математически (шум, тоны, огибающие), поэтому у них нет
авторских ограничений. Файлы создаются один раз в build/sfx/<имя>.wav.
Сцена ставит звук вызовом self.sfx("whoosh"), монтаж подмешивает его в ролик.
"""
from pathlib import Path
import wave

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parent.parent
SFX_DIR = ROOT / "build" / "sfx"
VERSION = "4"   # меняйте при правке генераторов, чтобы файлы пересоздались


def _t(d):
    return np.arange(int(SR * d)) / SR


def _noise(d, seed=0):
    return np.random.default_rng(seed).standard_normal(int(SR * d))


def _env(n, a=0.01, r=0.2, shape=3.0):
    """Огибающая: атака a сек, экспоненциальный спад к концу."""
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    dec = np.exp(-shape * np.clip(t - a, 0, None) / max(r, 1e-4))
    return att * dec


def _lp(x, k):
    """Простой однополюсный фильтр нижних частот, k в (0..1): меньше — глуше."""
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc)
        y[i] = acc
    return y


def _lp_fast(x, cutoff):
    """ФНЧ через БПФ (быстро для длинных звуков)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def _bp_fast(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
    return np.fft.irfft(X, len(x))


def _sweep_noise(d, f0, f1, seed=0, q=0.35):
    """Шум, полоса которого плывёт от f0 к f1 (основа «вжуха»)."""
    n = int(SR * d)
    x = _noise(d, seed)
    hop, win = 512, 2048
    out = np.zeros(n + win)
    w = np.hanning(win)
    for s in range(0, n, hop):
        seg = np.zeros(win)
        part = x[s:s + win]
        seg[:len(part)] = part
        fc = f0 * (f1 / f0) ** (s / n)
        X = np.fft.rfft(seg * w)
        f = np.fft.rfftfreq(win, 1 / SR)
        X *= np.exp(-((np.log(np.maximum(f, 1) / fc)) ** 2) / (2 * q ** 2))
        out[s:s + win] += np.fft.irfft(X, win)
    return out[:n]


def _norm(x, peak=0.8):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


# --- генераторы ---------------------------------------------------------------

def whoosh():          # переход / смена плана
    d = 0.55
    x = _sweep_noise(d, 300, 3200, seed=1)
    t = _t(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    return _norm(x * env, 0.6)


def swoosh_down():     # обратный переход / отъезд
    d = 0.5
    x = _sweep_noise(d, 2600, 260, seed=2)
    t = _t(d)
    return _norm(x * np.sin(np.pi * t / d) ** 1.4, 0.55)


def pop():             # появление подписи / иконки
    d = 0.14
    t = _t(d)
    f = 520 + 900 * np.exp(-t * 40)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.002, 0.05)
    return _norm(x, 0.55)


def click():           # мелкий щелчок (стрелка, отметка)
    d = 0.05
    x = _bp_fast(_noise(d, 3), 2000, 6000) * _env(int(SR * d), 0.0005, 0.012)
    return _norm(x, 0.45)


def tick():            # тиканье времени (бетон набирает прочность)
    d = 0.06
    t = _t(d)
    x = np.sin(2 * np.pi * 1800 * t) * _env(len(t), 0.0005, 0.015)
    return _norm(x, 0.4)


def ding():            # «правильно», итог
    d = 1.0
    t = _t(d)
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((880, 1), (1320, 0.4), (1760, 0.25), (2640, 0.1)))
    return _norm(x * _env(len(t), 0.003, 0.6), 0.45)


def buzz():            # «ошибка»
    d = 0.42
    t = _t(d)
    x = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.6 + np.sin(2 * np.pi * 116 * t)
    x = _lp_fast(x, 1400) * (np.clip(t / 0.01, 0, 1) * np.clip((d - t) / 0.05, 0, 1))
    return _norm(x, 0.4)


def thud():            # тяжёлый удар (блок встал, бадья упала)
    d = 0.45
    t = _t(d)
    f = 45 + 80 * np.exp(-t * 25)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.002, 0.25)
    hit = _lp_fast(_noise(d, 4), 900) * _env(len(t), 0.001, 0.04)
    return _norm(body + 0.5 * hit, 0.8)


def block():           # кладка блока: глухой «тук» + шорох раствора
    d = 0.3
    t = _t(d)
    body = np.sin(2 * np.pi * (180 + 120 * np.exp(-t * 60)) * t) * _env(len(t), 0.001, 0.07)
    grit = _bp_fast(_noise(d, 5), 1500, 5000) * _env(len(t), 0.004, 0.12) * 0.35
    return _norm(body + grit, 0.6)


def hammer():          # удар молотка по дереву/металлу
    d = 0.35
    t = _t(d)
    ring = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1250, 1), (2710, 0.5), (4100, 0.25)))
    x = ring * _env(len(t), 0.0005, 0.08) + _bp_fast(_noise(d, 6), 300, 3000) * _env(len(t), 0.0005, 0.02)
    return _norm(x, 0.55)


def dig():             # ковш врезается в грунт
    d = 0.9
    t = _t(d)
    x = _lp_fast(_noise(d, 7), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    env = np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
    return _norm(x * env, 0.6)


def dump():            # высыпание грунта / щебня
    d = 1.3
    x = _bp_fast(_noise(d, 8), 200, 2500)
    grains = (np.random.default_rng(9).random(len(x)) > 0.9985) * np.random.default_rng(10).random(len(x))
    k = np.exp(-np.arange(400) / 60)
    grains = np.convolve(grains, k, mode="same") * _bp_fast(_noise(d, 11), 1500, 6000)
    t = _t(d)
    env = np.clip(t / 0.1, 0, 1) * np.exp(-1.6 * t)
    return _norm((x * 0.6 + grains * 2) * env, 0.6)


def engine(d=10.0):     # мотор техники (циклический, обрезается монтажом)
    t = _t(d)
    f = 38 + 3 * np.sin(2 * np.pi * 0.7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 9))
    x *= 0.7 + 0.3 * np.sign(np.sin(ph / 2))   # «тарахтение» цилиндров
    x = _lp_fast(x + 0.15 * _noise(d, 12), 600)
    fade = np.clip(t / 0.3, 0, 1) * np.clip((d - t) / 0.4, 0, 1)
    return _norm(x * fade, 0.5)


def pour(d=6.0):       # заливка бетона: вязкое бульканье
    t = _t(d)
    x = _lp_fast(_noise(d, 13), 450)
    rng = np.random.default_rng(14)
    for s in rng.uniform(0, d - 0.2, 40):
        i = int(s * SR); n = int(0.08 * SR)
        tt = np.arange(n) / SR
        x[i:i + n] += np.sin(2 * np.pi * (140 + rng.uniform(0, 120)) * tt * (1 + 3 * tt)) * np.exp(-tt * 40) * 0.5
    fade = np.clip(t / 0.3, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    return _norm(x * fade, 0.5)


def vibro(d=6.0):      # виброплита / вибратор
    t = _t(d)
    x = np.sign(np.sin(2 * np.pi * 65 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 12 * t) ** 2)
    x = _lp_fast(x + 0.4 * _noise(d, 15), 900)
    fade = np.clip(t / 0.15, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
    return _norm(x * fade, 0.45)


def drill(d=5.0):      # бурение / шуруповёрт
    t = _t(d)
    f = 180 + 30 * np.sin(2 * np.pi * 3 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.2 * _bp_fast(_noise(d, 16), 800, 4000)
    fade = np.clip(t / 0.1, 0, 1) * np.clip((d - t) / 0.2, 0, 1)
    return _norm(x * fade, 0.35)


def saw(d=1.4):        # пила по дереву (ход туда-обратно)
    t = _t(d)
    stroke = np.abs(np.sin(2 * np.pi * 2.2 * t))
    x = _bp_fast(_noise(d, 17), 1200, 7000) * stroke
    fade = np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.15, 0, 1)
    return _norm(x * fade, 0.4)


def water(d=6.0):      # течение воды
    t = _t(d)
    x = _bp_fast(_noise(d, 18), 400, 3500) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * t))
    rng = np.random.default_rng(19)
    for s in rng.uniform(0, d - 0.1, 60):
        i = int(s * SR); n = int(0.03 * SR)
        tt = np.arange(n) / SR
        x[i:i + n] += np.sin(2 * np.pi * rng.uniform(800, 2400) * tt * (1 + 8 * tt)) * np.exp(-tt * 120) * 0.6
    fade = np.clip(t / 0.3, 0, 1) * np.clip((d - t) / 0.4, 0, 1)
    return _norm(x * fade, 0.35)


def wind(d=6.0):       # ветер / холод
    x = _sweep_noise(d, 400, 900, seed=20, q=0.5)
    t = _t(d)
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t + 1)
    fade = np.clip(t / 0.6, 0, 1) * np.clip((d - t) / 0.6, 0, 1)
    return _norm(x * fade, 0.35)


def crack():           # трещина
    d = 0.6
    rng = np.random.default_rng(21)
    x = np.zeros(int(SR * d))
    for s in np.sort(rng.uniform(0, 0.35, 14)):
        i = int(s * SR); n = int(0.025 * SR)
        x[i:i + n] += _bp_fast(_noise(0.025, int(s * 1e4)), 1000, 9000)[:n] * np.exp(-np.arange(n) / 150) * rng.uniform(0.4, 1)
    low = np.sin(2 * np.pi * 70 * _t(d)) * _env(len(x), 0.002, 0.2) * 0.4
    return _norm(x + low, 0.6)


def rise():            # нарастание перед раскрытием (хук, финал)
    d = 1.4
    t = _t(d)
    f = 200 * (8 ** (t / d))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + _sweep_noise(d, 300, 5000, seed=22) * 0.8
    return _norm(x * (t / d) ** 2, 0.5)


def birds(d=6.0):      # щебет — участок, природа, финал
    rng = np.random.default_rng(23)
    x = np.zeros(int(SR * d))
    for s in rng.uniform(0, d - 0.3, 9):
        i = int(s * SR)
        for k in range(rng.integers(2, 5)):
            n = int(0.07 * SR)
            tt = np.arange(n) / SR
            f0 = rng.uniform(2800, 4200)
            chirp = np.sin(2 * np.pi * (f0 + 1500 * np.sin(np.pi * tt / 0.07)) * tt) * np.sin(np.pi * tt / 0.07) ** 2
            j = i + k * int(0.09 * SR)
            x[j:j + n] += chirp[:len(x[j:j + n])]
    return _norm(x, 0.25)


LIBRARY = {f.__name__: f for f in (whoosh, swoosh_down, pop, click, tick, ding, buzz, thud, block, hammer, dig, dump,
                                   engine, pour, vibro, drill, saw, water, wind, crack, rise, birds)}


def path(name: str) -> Path:
    """Путь к wav-файлу эффекта; создаёт файл при первом обращении."""
    if name not in LIBRARY:
        raise KeyError(f"Нет звука «{name}». Есть: {', '.join(sorted(LIBRARY))}")
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    p = SFX_DIR / f"{name}.v{VERSION}.wav"
    if not p.exists():
        x = np.clip(LIBRARY[name](), -1, 1)
        stereo = np.stack([x, x], axis=1)
        pcm = (stereo * 32767).astype("<i2")
        with wave.open(str(p), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(pcm.tobytes())
    return p


if __name__ == "__main__":
    for n in LIBRARY:
        print(path(n))
