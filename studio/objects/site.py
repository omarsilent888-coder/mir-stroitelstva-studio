"""Стройплощадка: разметка, отвалы грунта, опалубка, образцы грунта, вид сверху."""
import numpy as np
from manim import (VGroup, Rectangle, RoundedRectangle, Circle, Ellipse, Polygon, Line, Dot,
                   DashedLine, ArcBetweenPoints, UP, DOWN, LEFT, RIGHT, ORIGIN, PI)

from ..style import P, S


# ---------- вид сбоку ----------

def soil_pile(width=2.2, height=0.9, color=None):
    """Отвал грунта (куча земли), опорная точка — середина основания."""
    pts = [[-width / 2, 0, 0], [-width * 0.3, height * 0.75, 0], [0, height, 0],
           [width * 0.32, height * 0.7, 0], [width / 2, 0, 0]]
    pile = Polygon(*pts, fill_color=color or P.TOPSOIL, fill_opacity=1,
                   stroke_color=P.INK, stroke_width=S.OUTLINE_THIN).round_corners(0.25)
    return pile


def soil_column(layers, width=0.5):
    """Колонка образца грунта из скважины: layers = [(цвет, высота), ...] сверху вниз."""
    g = VGroup()
    y = 0
    for color, h in layers:
        r = Rectangle(width=width, height=h, fill_color=color, fill_opacity=1,
                      stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        r.move_to([0, y - h / 2, 0])
        g.add(r)
        y -= h
    return g


def formwork(x0, x1, y_bottom, height, thickness=0.08):
    """Опалубка в разрезе: две доски по краям плиты + колышки."""
    def board(x):
        b = Rectangle(width=thickness, height=height + 0.1, fill_color=P.WOOD, fill_opacity=1,
                      stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        b.move_to([x, y_bottom + (height + 0.1) / 2, 0])
        peg = Polygon([x - 0.03, y_bottom + 0.15, 0], [x + 0.03, y_bottom + 0.15, 0], [x, y_bottom - 0.25, 0],
                      fill_color=P.WOOD_DARK, fill_opacity=1, stroke_width=0)
        return VGroup(peg, b)
    return VGroup(board(x0 - thickness / 2), board(x1 + thickness / 2))


def rebar_mesh(x0, x1, y0, y1, step=0.3):
    """Арматурный каркас в разрезе: два продольных ряда + поперечины (точки-сечения)."""
    g = VGroup()
    for y in (y0, y1):
        g.add(Line([x0, y, 0], [x1, y, 0], stroke_color=P.REBAR, stroke_width=4))
    for x in np.arange(x0 + step / 2, x1, step):
        g.add(Line([x, y0, 0], [x, y1, 0], stroke_color=P.REBAR, stroke_width=2, stroke_opacity=0.8))
        for y in (y0, y1):
            g.add(Dot([x, y, 0], radius=0.035, color=P.REBAR))
    return g


def snow_cap(points, thickness=0.12):
    """Слой снега вдоль ломаной (например, по скату крыши)."""
    pts = [np.array(p) for p in points]
    top = [p + UP * thickness for p in pts]
    return Polygon(*pts, *reversed(top), fill_color="#FFFFFF", fill_opacity=1,
                   stroke_color=P.COLD, stroke_width=1.5)


# ---------- вид сверху ----------

def grass_top(width, height, seed=3):
    g = VGroup()
    base = Rectangle(width=width, height=height, fill_color=P.GRASS, fill_opacity=1, stroke_width=0)
    g.add(base)
    rng = np.random.default_rng(seed)
    tufts = VGroup()
    for _ in range(int(width * height * 1.5)):
        x, y = rng.uniform(-width / 2, width / 2), rng.uniform(-height / 2, height / 2)
        tufts.add(Ellipse(width=rng.uniform(0.15, 0.4), height=rng.uniform(0.08, 0.18)).move_to([x, y, 0]))
    tufts.set_fill(P.GRASS_DARK, 0.35).set_stroke(width=0)
    g.add(tufts)
    return g


def tree_top(radius=0.6, kind="round"):
    color = P.GRASS_DARK if kind == "pine" else P.GRASS
    shadow = Circle(radius=radius, fill_color=P.INK, fill_opacity=0.18, stroke_width=0).shift(RIGHT * 0.12 + DOWN * 0.12)
    crown = Circle(radius=radius, fill_color=color, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
    light = Circle(radius=radius * 0.45, fill_color="#FFFFFF", fill_opacity=0.15, stroke_width=0).shift(UP * radius * 0.3 + LEFT * radius * 0.3)
    return VGroup(shadow, crown, light)


class BatterBoards(VGroup):
    """Обноска (вид сверху): П-образные рамы из столбиков и досок у каждого угла будущего дома.

    corners — 4 угла прямоугольника дома; offset — отступ рамы от углов.
    self.boards — доски, self.posts — столбики, self.strings(corners) — шнуры через углы.
    """

    def __init__(self, w, h, center=ORIGIN, offset=0.8, arm=1.0, **kw):
        super().__init__(**kw)
        cx, cy = center[0], center[1]
        self.w, self.h, self.center_pt, self.offset = w, h, np.array(center, dtype=float), offset
        self.boards, self.posts = VGroup(), VGroup()
        for sx in (-1, 1):
            for sy in (-1, 1):
                corner = np.array([cx + sx * (w / 2 + offset), cy + sy * (h / 2 + offset), 0])
                b1 = Line(corner, corner + np.array([-sx * arm, 0, 0]))
                b2 = Line(corner, corner + np.array([0, -sy * arm, 0]))
                for b in (b1, b2):
                    b.set_stroke(P.WOOD, 10)
                    self.boards.add(b)
                for p in (corner, corner + np.array([-sx * arm, 0, 0]), corner + np.array([0, -sy * arm, 0])):
                    self.posts.add(Rectangle(width=0.14, height=0.14, fill_color=P.WOOD_DARK, fill_opacity=1,
                                             stroke_color=P.INK, stroke_width=1).move_to(p))
        self.add(self.boards, self.posts)

    def strings(self, corners=None):
        """Шнуры: по два через каждую сторону дома, от доски до доски."""
        cx, cy = self.center_pt[:2]
        w, h, o = self.w, self.h, self.offset + 0.15
        if corners is None:
            corners = [np.array([cx + sx * w / 2, cy + sy * h / 2, 0]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        xs = sorted({round(c[0], 4) for c in corners})
        ys = sorted({round(c[1], 4) for c in corners})
        g = VGroup()
        for x in xs:
            g.add(Line([x, cy - h / 2 - o, 0], [x, cy + h / 2 + o, 0]))
        for y in ys:
            g.add(Line([cx - w / 2 - o, y, 0], [cx + w / 2 + o, y, 0]))
        return g.set_stroke("#FFFFFF", 2.5)


def house_top(w, h, center=ORIGIN):
    """Дом сверху: двускатная крыша (две половины) + конёк."""
    cx, cy = center[0], center[1]
    a = Rectangle(width=w + 0.4, height=h / 2 + 0.2, fill_color=P.ROOF, fill_opacity=1,
                  stroke_color=P.ROOF_DARK, stroke_width=S.OUTLINE).move_to([cx, cy + h / 4 + 0.1, 0])
    b = Rectangle(width=w + 0.4, height=h / 2 + 0.2, fill_color=P.ROOF_DARK, fill_opacity=1,
                  stroke_color=P.ROOF_DARK, stroke_width=S.OUTLINE).move_to([cx, cy - h / 4 - 0.1, 0])
    ridge = Line([cx - w / 2 - 0.2, cy, 0], [cx + w / 2 + 0.2, cy, 0], stroke_color=P.INK, stroke_width=4)
    return VGroup(a, b, ridge)
