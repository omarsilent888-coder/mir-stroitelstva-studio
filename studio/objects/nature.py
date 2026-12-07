"""Природа и участок: небо, солнце, облака, деревья, грунт в разрезе."""
import numpy as np
from manim import (VGroup, Rectangle, Circle, Ellipse, Polygon, RoundedRectangle,
                   Line, Text, UP, DOWN, LEFT, RIGHT, ORIGIN, config)

from ..style import P, S, FONT


def sky(width=None, height=None):
    """Фон-небо с вертикальным градиентом."""
    w = width or config.frame_width * 1.6
    h = height or config.frame_height * 1.6
    r = Rectangle(width=w, height=h, stroke_width=0)
    r.set_fill(color=[P.SKY_BOTTOM, P.SKY_TOP], opacity=1)
    r.set_sheen_direction(UP)
    return r


def sun(radius=0.6):
    core = Circle(radius=radius, fill_color=P.SUN, fill_opacity=1, stroke_width=0)
    glow = Circle(radius=radius * 1.45, fill_color=P.SUN, fill_opacity=0.25, stroke_width=0)
    return VGroup(glow, core)


def cloud(scale=1.0):
    parts = [
        Ellipse(width=1.6, height=0.7).shift(LEFT * 0.1),
        Circle(radius=0.38).shift(LEFT * 0.45 + UP * 0.2),
        Circle(radius=0.5).shift(RIGHT * 0.15 + UP * 0.28),
        Circle(radius=0.32).shift(RIGHT * 0.6 + UP * 0.08),
    ]
    g = VGroup(*parts)
    g.set_fill(P.CLOUD, 1).set_stroke(width=0)
    return g.scale(scale)


def tree(height=1.8, kind="round"):
    """Дерево: kind = round (лиственное) | pine (хвойное)."""
    trunk = Rectangle(width=0.16 * height / 1.8, height=height * 0.45,
                      fill_color=P.WOOD_DARK, fill_opacity=1,
                      stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
    trunk.move_to(ORIGIN, aligned_edge=DOWN)
    if kind == "pine":
        crowns = VGroup()
        for i in range(3):
            w = height * (0.62 - i * 0.14)
            tri = Polygon([-w / 2, 0, 0], [w / 2, 0, 0], [0, height * 0.42, 0])
            tri.shift(UP * (height * 0.3 + i * height * 0.18))
            crowns.add(tri)
        crowns.set_fill(P.GRASS_DARK, 1).set_stroke(P.INK, S.OUTLINE_THIN)
    else:
        r = height * 0.3
        crowns = VGroup(
            Circle(radius=r).shift(UP * (height * 0.62)),
            Circle(radius=r * 0.8).shift(UP * (height * 0.5) + LEFT * r * 0.75),
            Circle(radius=r * 0.8).shift(UP * (height * 0.5) + RIGHT * r * 0.75),
        )
        crowns.set_fill(P.GRASS, 1).set_stroke(P.INK, S.OUTLINE_THIN)
        # мягкая тень внутри кроны
        shade = Circle(radius=r * 0.55, fill_color=P.GRASS_DARK, fill_opacity=0.5,
                       stroke_width=0).shift(UP * height * 0.5 + RIGHT * r * 0.3)
        crowns.add(shade)
    return VGroup(trunk, crowns)


# Описание слоёв грунта: (название, цвет, толщина в единицах сцены)
DEFAULT_SOIL = [
    ("Почвенный слой", P.TOPSOIL, 0.35),
    ("Суглинок", P.LOAM, 0.9),
    ("Глина", P.CLAY, 1.0),
    ("Песок", P.SAND, 1.2),
]


class Ground(VGroup):
    """Земля: травяной покров сверху и слои грунта в разрезе.

    ground.surface_y — уровень поверхности земли.
    ground.layers — словарь слоёв по названию (для подсветки/подписей).
    """

    def __init__(self, width=20, surface_y=-1.2, soil=None, show_texture=True, **kw):
        super().__init__(**kw)
        soil = soil or DEFAULT_SOIL
        self.surface_y = surface_y
        self.layers = {}
        y = surface_y
        rng = np.random.default_rng(7)
        for name, color, h in soil:
            rect = Rectangle(width=width, height=h, fill_color=color, fill_opacity=1, stroke_width=0)
            rect.move_to([0, y - h / 2, 0])
            layer = VGroup(rect)
            if show_texture:
                # «камешки» — немного фактуры, детерминированно (одинаково между рендерами)
                n = int(width * h * 3)
                dots = VGroup()
                for _ in range(n):
                    x = rng.uniform(-width / 2, width / 2)
                    yy = rng.uniform(y - h + 0.05, y - 0.05)
                    rr = rng.uniform(0.015, 0.045)
                    dots.add(Ellipse(width=rr * 2.4, height=rr * 1.6).move_to([x, yy, 0]))
                dots.set_fill(P.INK, 0.12).set_stroke(width=0)
                layer.add(dots)
            self.layers[name] = layer
            self.add(layer)
            y -= h
        self.bottom_y = y
        grass = Rectangle(width=width, height=0.14, fill_color=P.GRASS, fill_opacity=1, stroke_width=0)
        grass.move_to([0, surface_y + 0.03, 0])
        edge = Line([-width / 2, surface_y + 0.1, 0], [width / 2, surface_y + 0.1, 0],
                    stroke_color=P.GRASS_DARK, stroke_width=S.OUTLINE)
        self.grass = VGroup(grass, edge)
        self.add(self.grass)

    def layer_label(self, name, x=-5.5):
        layer = self.layers[name][0]
        t = Text(name, font=FONT, font_size=22, color=P.PAPER, weight="SEMIBOLD")
        t.move_to([x, layer.get_center()[1], 0])
        return t
