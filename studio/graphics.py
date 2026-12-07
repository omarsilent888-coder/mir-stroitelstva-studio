"""Графический модуль: подписи, выноски, стрелки, размеры, подсветка, потоки."""
import numpy as np
from manim import (VGroup, VMobject, Text, RoundedRectangle, Line, Arrow, Dot, Circle,
                   SurroundingRectangle, DoubleArrow, CurvedArrow, MoveAlongPath,
                   FadeIn, FadeOut, Create, GrowFromCenter, Succession, AnimationGroup,
                   LaggedStart, UpdateFromAlphaFunc, smooth, linear, rate_functions,
                   UP, DOWN, LEFT, RIGHT, ORIGIN, config)

from .style import P, S, FONT


def label(text, size=28, color=None, weight="SEMIBOLD"):
    return Text(text, font=FONT, font_size=size, color=color or P.INK, weight=weight)


class Plate(VGroup):
    """Короткая подпись на светлой плашке."""

    def __init__(self, text, size=30, color=None, fill=None, pad=0.18, **kw):
        super().__init__(**kw)
        self.text = label(text, size=size, color=color)
        self.bg = RoundedRectangle(width=self.text.width + pad * 2, height=self.text.height + pad * 1.6,
                                   corner_radius=0.12, fill_color=fill or P.PAPER, fill_opacity=0.96,
                                   stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        self.bg.move_to(self.text)
        self.add(self.bg, self.text)


class Callout(VGroup):
    """Выноска: точка на объекте, линия и подпись.

    Callout("Песчаная подушка", target=point, direction=UR)
    """

    def __init__(self, text, target, direction=UP + RIGHT, length=1.2, size=26, **kw):
        super().__init__(**kw)
        target = np.array(target if not hasattr(target, "get_center") else target.get_center())
        d = np.array(direction, dtype=float); d /= np.linalg.norm(d)
        elbow = target + d * length
        self.dot = Dot(target, radius=0.07, color=P.ACCENT)
        self.ring = Circle(radius=0.14, stroke_color=P.ACCENT, stroke_width=3).move_to(target)
        self.plate = Plate(text, size=size)
        side = RIGHT if d[0] >= 0 else LEFT
        self.plate.next_to(elbow, side, buff=0.08)
        self.line = VMobject(stroke_color=P.INK, stroke_width=2.5)
        self.line.set_points_as_corners([target, elbow, elbow + side * 0.05])
        self.add(self.line, self.ring, self.dot, self.plate)

    def appear(self, run_time=0.8):
        return Succession(
            AnimationGroup(GrowFromCenter(self.dot), GrowFromCenter(self.ring)),
            Create(self.line),
            FadeIn(self.plate, shift=0.1 * RIGHT),
            run_time=run_time,
        )


class Dimension(VGroup):
    """Размерная линия с подписью (например «0,5 м»)."""

    def __init__(self, start, end, text, offset=0.3, size=22, **kw):
        super().__init__(**kw)
        start, end = np.array(start, dtype=float), np.array(end, dtype=float)
        v = end - start
        n = np.array([-v[1], v[0], 0]); n /= np.linalg.norm(n)
        a, b = start + n * offset, end + n * offset
        self.arrow = DoubleArrow(a, b, buff=0, stroke_width=2.5, color=P.INK,
                                 tip_length=0.14, max_tip_length_to_length_ratio=0.2)
        ticks = VGroup(Line(start, a + n * 0.08), Line(end, b + n * 0.08)).set_stroke(P.INK_SOFT, 1.5)
        self.text = label(text, size=size).next_to(self.arrow, n, buff=0.08)
        self.add(ticks, self.arrow, self.text)


def highlight(mob, color=None, buff=0.08):
    """Рамка-подсветка вокруг детали."""
    return SurroundingRectangle(mob, color=color or P.ACCENT, buff=buff, corner_radius=0.08, stroke_width=4)


class Flow(VGroup):
    """Поток частиц вдоль пути: тепло, вода, воздух, ток.

    path — VMobject (линия/кривая). Частицы бегут бесконечно через updater,
    пока поток добавлен в сцену; скорость в долях пути за секунду.
    """

    def __init__(self, path, color=None, n=10, radius=0.06, speed=0.35, kind="dots", **kw):
        super().__init__(**kw)
        self.path, self.speed, self.t = path, speed, 0.0
        color = color or P.HEAT
        for i in range(n):
            if kind == "dots":
                m = Dot(radius=radius, color=color)
            else:  # короткие «чёрточки»
                m = Line(LEFT * radius * 2, RIGHT * radius * 2, stroke_color=color, stroke_width=5)
            m.phase = i / n
            self.add(m)
        self._place()
        self.add_updater(lambda m, dt: m._tick(dt))

    def _place(self):
        for m in self.submobjects:
            a = (m.phase + self.t) % 1.0
            m.move_to(self.path.point_from_proportion(a))
            # плавное появление/исчезание на концах пути
            fade = min(1.0, a / 0.08, (1 - a) / 0.08)
            m.set_opacity(max(0.0, fade))

    def _tick(self, dt):
        self.t += dt * self.speed
        self._place()
