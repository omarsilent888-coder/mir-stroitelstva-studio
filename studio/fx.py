"""«Живость» кадра: параллакс, качание деревьев, птицы, дым, пыль, тени.

Всё это фоновые движения, которые делают картинку богаче, не отвлекая от главного.
"""
import numpy as np
from manim import (VGroup, VMobject, Circle, Ellipse, Dot, Polygon, ArcBetweenPoints, AnimationGroup,
                   UpdateFromAlphaFunc, Polygon, rate_functions, UP, DOWN, LEFT, RIGHT, ORIGIN, PI)

from .style import P, c


def parallax(scene, mob, k=0.6):
    """Дальний план движется медленнее камеры (k=0 — стоит в кадре, 1 — как обычный объект)."""
    f = scene.camera.frame
    c0 = f.get_center().copy()
    base = mob.get_center().copy()
    mob.add_updater(lambda m: m.move_to(base + (f.get_center() - c0) * (1 - k)))
    return mob


def hills(width=40, y=-1.2, color=None, height=1.6, seed=3, n=9):
    """Дальние холмы (силуэт) — фон для глубины."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(-width / 2, width / 2, n)
    top = [np.array([x, y + rng.uniform(0.35, 1.0) * height, 0]) for x in xs]
    pts = [np.array([-width / 2, y - 0.2, 0])] + top + [np.array([width / 2, y - 0.2, 0])]
    m = VMobject(fill_color=color or c("#A8D5A2"), fill_opacity=1, stroke_width=0)
    m.set_points_smoothly(pts)
    m.add_line_to(pts[0])
    return m


def sway(mob, amp=0.03, speed=1.1, phase=0.0):
    """Лёгкое покачивание (деревья на ветру): наклон вокруг основания."""
    pivot = mob.get_bottom().copy()
    state = {"t": phase, "a": 0.0}

    def upd(m, dt):
        state["t"] += dt
        a = amp * np.sin(2 * PI * speed * state["t"])
        m.rotate(a - state["a"], about_point=pivot)
        state["a"] = a
    mob.add_updater(upd)
    return mob


def bird(size=0.18):
    w = VMobject(stroke_color=P.INK, stroke_width=2.2)
    w.set_points_as_corners([LEFT * size, UP * size * 0.4 + LEFT * size * 0.4, ORIGIN,
                             UP * size * 0.4 + RIGHT * size * 0.4, RIGHT * size])
    return w


def birds(n=3, start=(-9, 2.6), velocity=(1.2, 0.05), seed=5):
    """Стайка птиц, летящих через кадр, с взмахами крыльев."""
    rng = np.random.default_rng(seed)
    g = VGroup()
    for i in range(n):
        b = bird(rng.uniform(0.12, 0.2)).move_to([start[0] - i * 0.6, start[1] + rng.uniform(-0.4, 0.4), 0])
        b.phase = rng.uniform(0, 1)
        b.rest = b.copy()
        g.add(b)
    v = np.array([velocity[0], velocity[1], 0])
    state = {"t": 0.0}

    def upd(m, dt):
        state["t"] += dt
        for b in m:
            b.rest.shift(v * dt)
            flap = np.sin(2 * PI * (3 * state["t"] + b.phase))
            b.become(b.rest.copy().stretch(0.4 + 0.6 * abs(flap), 1)).shift(UP * 0.03 * flap)
    g.add_updater(upd)
    return g


def shadow(width=1.0, opacity=0.18):
    return Ellipse(width=width, height=width * 0.16, fill_color=P.INK, fill_opacity=opacity, stroke_width=0)


def smoke(scene, source, every=0.35, color=None, rise=0.9, life=1.6, size=0.12):
    """Дым из трубы техники: source — функция, возвращающая точку выхлопа."""
    group = VGroup()
    state = {"acc": 0.0, "k": 0}

    def upd(g, dt):
        state["acc"] += dt
        if state["acc"] >= every:
            state["acc"] = 0
            state["k"] += 1
            p = Circle(radius=size, fill_color=color or c("#9AA0A6"), fill_opacity=0.55, stroke_width=0).move_to(source())
            p.age = 0.0
            g.add(p)
        for p in list(g):
            p.age += dt
            p.shift(UP * rise * dt + LEFT * 0.25 * dt)
            p.scale(1 + 0.6 * dt)
            p.set_fill(opacity=max(0, 0.55 * (1 - p.age / life)))
            if p.age > life:
                g.remove(p)
    group.add_updater(upd)
    scene.add(group)
    return group


def dust(point, color=None, n=9, spread=0.9, run_time=0.9, size=0.13, seed=0):
    """Облачко пыли / брызги: частицы разлетаются и тают (удар ковша, высыпание, падение блока)."""
    rng = np.random.default_rng(seed)
    point = np.array(point, dtype=float)
    parts = VGroup(*[Circle(radius=size * rng.uniform(0.6, 1.3), fill_color=color or c("#C8B08A"), fill_opacity=0.8,
                            stroke_width=0).move_to(point) for _ in range(n)])
    dirs = [np.array([np.cos(a), abs(np.sin(a)) * 0.8 + 0.15, 0]) * rng.uniform(0.4, 1.0) * spread
            for a in rng.uniform(0, PI, n)]
    starts = [p.copy() for p in parts]

    def upd(g, a):
        e = rate_functions.ease_out_cubic(a)
        for p, s, d in zip(g, starts, dirs):
            p.become(s.copy().shift(d * e).scale(1 + 1.2 * e).set_fill(opacity=0.8 * (1 - a)))
    return UpdateFromAlphaFunc(parts, upd, run_time=run_time, remover=True)


def shake(scene, amp=0.06, run_time=0.35, freq=22):
    """Тряска кадра (удар, падение тяжёлого груза)."""
    f = scene.camera.frame
    state = {"off": np.zeros(3)}

    def upd(m, a):
        decay = 1 - a
        off = np.array([np.sin(a * freq * 2 * PI), np.cos(a * freq * 1.7 * PI), 0]) * amp * decay
        m.shift(off - state["off"])
        state["off"] = off
    return UpdateFromAlphaFunc(f, upd, run_time=run_time)
