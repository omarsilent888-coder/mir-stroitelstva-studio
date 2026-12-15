"""Оформление вертикальных роликов (Shorts): заголовок сверху, шкала прогресса, подписи этапов."""
import numpy as np
from manim import *  # noqa: F401,F403

from studio.graphics import Plate
from studio.style import P, c


def header(scene, text, color=None, size=40):
    """Крупный заголовок, прибитый к верху кадра."""
    f = scene.camera.frame
    h = Plate(text, size=size, color=color or P.INK).set_z_index(80)
    _stick(h, f, 0.09)
    return h


REF_W = 6.4   # ширина кадра, под которую задаются размеры оформления


def _stick(m, f, dy):
    """Держать плашку у верха кадра, с размером пропорционально зуму (и не шире 92% кадра)."""
    nat = m.width

    def upd(mob):
        w = min(nat * f.width / REF_W, 0.92 * f.width)
        mob.set(width=w)
        mob.move_to(f.get_top() + DOWN * (dy * f.width + mob.height / 2))
    m.add_updater(upd)
    upd(m)


def progress(scene, steps):
    """Шкала из steps сегментов под заголовком; возвращает функцию step(k) -> анимация."""
    f = scene.camera.frame
    segs = VGroup(*[RoundedRectangle(width=1, height=0.16, corner_radius=0.08, fill_color=c("#FFFFFF"), fill_opacity=0.7,
                                     stroke_color=P.INK, stroke_width=2) for _ in range(steps)]).arrange(RIGHT, buff=0.08)
    segs.set_z_index(80)

    def place(m):
        m.set(width=f.width * 0.8)
        m.move_to(f.get_top() + DOWN * (0.31 * f.width))
    segs.add_updater(place)

    def step(k, color=None):
        col = color or P.ACCENT
        return UpdateFromAlphaFunc(segs[k], lambda m, a: m.set_fill(interpolate_color(ManimColor("#FFFFFF"), ManimColor(col), a), 0.7 + 0.3 * a))
    return segs, step


def stage(scene, text, color=None, size=34):
    """Подпись этапа под шкалой (меняется по ходу ролика)."""
    f = scene.camera.frame
    t = Plate(text, size=size, color=color or P.INK).set_z_index(80)
    _stick(t, f, 0.37)
    return t
