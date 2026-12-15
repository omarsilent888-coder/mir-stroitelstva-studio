"""Электроинструмент и его «внутренности»: дрель, перфоратор, шестерни, бур, бетон в разрезе."""
import numpy as np
from manim import (VGroup, VMobject, Circle, Ellipse, Rectangle, RoundedRectangle, Polygon, Line, Dot, Annulus,
                   UP, DOWN, LEFT, RIGHT, ORIGIN, PI, TAU)

from ..style import P, S, c

INK = dict(stroke_color=P.INK, stroke_width=2.2)
DRILL_GREEN = c("#2A9D8F")
HAMMER_RED = c("#D62828")


def gear(radius=0.6, teeth=12, color=None, hole=True):
    """Шестерня (вид сбоку). Вращать: .rotate(angle)."""
    pts = []
    depth = min(0.14, radius * 0.22)
    for i in range(teeth):
        a0 = TAU * i / teeth
        for da, r in ((0.0, radius - depth), (0.18, radius), (0.5, radius), (0.68, radius - depth)):
            a = a0 + TAU / teeth * da
            pts.append([r * np.cos(a), r * np.sin(a), 0])
    g = VGroup(Polygon(*pts, fill_color=color or P.METAL, fill_opacity=1, **INK))
    if hole:
        g.add(Circle(radius=radius * 0.18, fill_color=P.INK_SOFT, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5))
        for k in range(3):
            a = TAU * k / 3
            g.add(Line([0, 0, 0], [radius * 0.55 * np.cos(a), radius * 0.55 * np.sin(a), 0], stroke_color=P.INK, stroke_width=2, stroke_opacity=0.5))
    return g


class Bit(VGroup):
    """Сверло/бур, смотрит вправо, хвостовик слева в начале координат. length — длина.
    flutes — спиральные канавки (полосы), spin(dt) сдвигает их, создавая вращение.
    carbide=True — твердосплавная напайка на кончике (бур по бетону)."""

    def __init__(self, length=1.6, width=0.12, carbide=False, sds=False, **kw):
        super().__init__(**kw)
        self.length, self.width = length, width
        shank_len = length * 0.3
        self.shank = Rectangle(width=shank_len, height=width, fill_color=P.METAL, fill_opacity=1, **INK).move_to([shank_len / 2, 0, 0])
        if sds:   # пазы хвостовика SDS
            self.shank.add(*[Rectangle(width=shank_len * 0.45, height=width * 0.25, fill_color=P.INK_SOFT, fill_opacity=1, stroke_width=0)
                             .move_to([shank_len * 0.4, s * width * 0.22, 0]) for s in (-1, 1)])
        body_len = length - shank_len
        tip = Polygon([shank_len, -width / 2, 0], [length - width * 0.7, -width / 2, 0], [length, 0, 0], [length - width * 0.7, width / 2, 0],
                      [shank_len, width / 2, 0], fill_color=c("#B8BEC6"), fill_opacity=1, **INK)
        self.body = tip
        self.flutes = VGroup()
        n = int(body_len / (width * 1.3))
        for i in range(n):
            x = shank_len + i * width * 1.3
            self.flutes.add(Line([x, -width / 2, 0], [x + width * 0.7, width / 2, 0], stroke_color=P.INK_SOFT, stroke_width=2.5))
        self._phase = 0.0
        self.add(self.shank, self.body, self.flutes)
        self._flutes_rest = self.flutes.copy()
        self.remove(self.shank, self.body, self.flutes)
        self._rest_anchor = self.shank.get_left().copy()
        self.add(self.shank, self.body, self.flutes)
        if carbide:
            self.tip = Polygon([length - width * 1.1, -width * 0.75, 0], [length, 0, 0], [length - width * 1.1, width * 0.75, 0],
                               fill_color=c("#E9ECEF"), fill_opacity=1, **INK)
            self.add(self.tip)

    def spin(self, speed=3.0):
        """Обновлятор: канавки «бегут», будто сверло вращается."""
        step = self.width * 1.3

        def upd(m, dt):
            m._phase = (m._phase + dt * speed * step * 4) % step
            off = m.shank.get_left() - m._rest_anchor
            for f, r in zip(m.flutes, m._flutes_rest):
                f.become(r.copy().shift(off + m._axis() * m._phase))
        return upd

    def _axis(self):
        v = self.body.get_right() - self.shank.get_left()
        return v / (np.linalg.norm(v) or 1)

    def tip_point(self):
        return self.body.get_right()


class Drill(VGroup):
    """Дрель (kind="drill", зелёная) или перфоратор (kind="hammer", красный), вид сбоку, смотрит вправо.
    Опора — точка хвата рукоятки в начале координат. Части: shell (корпус), handle, chuck, bit, motor, inner.
    cutaway(k) — сделать корпус прозрачным (0..1) и показать внутренности."""

    def __init__(self, kind="drill", bit_len=None, **kw):
        super().__init__(**kw)
        col = DRILL_GREEN if kind == "drill" else HAMMER_RED
        dark = c("#22313F")
        self.kind = kind
        L = 1.9 if kind == "drill" else 2.6
        y0 = 0.55
        self.shell = RoundedRectangle(width=L, height=0.62, corner_radius=0.18, fill_color=col, fill_opacity=1, **INK).move_to([L / 2 - 0.55, y0, 0])
        self.handle = Polygon([-0.25, y0 - 0.25, 0], [0.12, y0 - 0.25, 0], [0.05, -0.45, 0], [-0.32, -0.45, 0], fill_color=dark, fill_opacity=1, **INK)
        battery = RoundedRectangle(width=0.7, height=0.2, corner_radius=0.05, fill_color=dark, fill_opacity=1, **INK).move_to([-0.12, -0.52, 0])
        trigger = RoundedRectangle(width=0.08, height=0.18, corner_radius=0.03, fill_color=c("#F4A261"), fill_opacity=1, **INK).move_to([0.17, y0 - 0.37, 0])
        vents = VGroup(*[Line([-0.4 + i * 0.09, y0 + 0.12, 0], [-0.4 + i * 0.09, y0 - 0.1, 0], stroke_color=dark, stroke_width=3) for i in range(4)])
        x_ch = self.shell.get_right()[0]
        self.chuck = VGroup(RoundedRectangle(width=0.42, height=0.36, corner_radius=0.06, fill_color=dark, fill_opacity=1, **INK).move_to([x_ch + 0.19, y0, 0]))
        if kind == "hammer":
            self.chuck.add(Rectangle(width=0.08, height=0.42, fill_color=c("#3C4A57"), fill_opacity=1, **INK).move_to([x_ch + 0.1, y0, 0]))
            side = RoundedRectangle(width=0.12, height=0.7, corner_radius=0.05, fill_color=dark, fill_opacity=1, **INK).move_to([x_ch - 0.3, y0 - 0.55, 0])
            self.side_handle = side
        bl = bit_len or (1.3 if kind == "drill" else 1.7)
        self.bit = Bit(bl, 0.1 if kind == "drill" else 0.13, carbide=(kind == "hammer"), sds=(kind == "hammer"))
        self.bit.move_to([x_ch + 0.32 + bl / 2 - 0.25, y0, 0])
        # внутренности (видны в разрезе)
        motor = VGroup(RoundedRectangle(width=0.7, height=0.4, corner_radius=0.06, fill_color=c("#B87333"), fill_opacity=1, **INK),
                       *[Line([-0.3 + i * 0.1, -0.18, 0], [-0.3 + i * 0.1, 0.18, 0], stroke_color=c("#7A4A1E"), stroke_width=3) for i in range(7)]
                       ).move_to([-0.15, y0, 0])
        self.motor = motor
        inner = VGroup(motor)
        if kind == "drill":
            g1 = gear(0.12, 8, c("#C0C6CC")).move_to([0.42, y0 + 0.12, 0])
            g2 = gear(0.2, 14, c("#9AA3AD")).move_to([0.68, y0 - 0.02, 0])
            inner.add(g1, g2)
            self.gears = (g1, g2)
        else:
            cyl = Rectangle(width=0.9, height=0.24, fill_color=c("#E9ECEF"), fill_opacity=1, **INK).move_to([1.15, y0, 0])
            piston = Rectangle(width=0.14, height=0.22, fill_color=c("#6C757D"), fill_opacity=1, **INK).move_to([0.82, y0, 0])
            ram = Rectangle(width=0.24, height=0.2, fill_color=c("#495057"), fill_opacity=1, **INK).move_to([1.3, y0, 0])
            crank = gear(0.16, 10, c("#C0C6CC")).move_to([0.42, y0, 0])
            inner.add(crank, cyl, piston, ram)
            self.gears = (crank,)
            self.piston, self.ram = piston, ram
        self.inner = inner.set_opacity(0)
        self.grip = Dot([-0.1, 0.05, 0], radius=0.001, fill_opacity=0, stroke_width=0)
        parts = [self.grip, self.handle, battery, self.shell, vents, trigger, self.chuck, self.bit, inner]
        if kind == "hammer":
            parts.insert(0, self.side_handle)
        self.add(*parts)

    def cutaway(self, k=1.0):
        """k=1: корпус полупрозрачный, внутренности видны."""
        self.shell.set_fill(opacity=1 - 0.8 * k)
        self.inner.set_opacity(k)
        self.bit.set_z_index(self.inner.z_index)
        return self


def concrete_block(width=3.0, height=2.0, seed=3, stones=26):
    """Бетон в разрезе: серая масса с камешками щебня."""
    rng = np.random.default_rng(seed)
    base = Rectangle(width=width, height=height, fill_color=P.CONCRETE, fill_opacity=1, **INK)
    g = VGroup(base)
    for _ in range(stones):
        r = rng.uniform(0.08, 0.2)
        n = rng.integers(5, 8)
        cx, cy = rng.uniform(-width / 2 + r, width / 2 - r), rng.uniform(-height / 2 + r, height / 2 - r)
        pts = [[cx + r * rng.uniform(0.7, 1.1) * np.cos(a), cy + r * rng.uniform(0.7, 1.1) * np.sin(a), 0]
               for a in np.sort(rng.uniform(0, TAU, n))]
        g.add(Polygon(*pts, fill_color=rng.choice([c("#8D8D8D"), c("#A39E93"), c("#7C7A75")]), fill_opacity=1,
                      stroke_color=P.INK_SOFT, stroke_width=1.2))
    for _ in range(40):
        g.add(Dot([rng.uniform(-width / 2, width / 2), rng.uniform(-height / 2, height / 2), 0], radius=0.012, color=P.INK_SOFT))
    g.base = base
    return g


def room(width=16, floor_y=-2.2, wall=None):
    """Комната: стена и пол (фон для сцен с инструментом)."""
    w = Rectangle(width=width, height=12, fill_color=wall or c("#F1E9DA"), fill_opacity=1, stroke_width=0).move_to([0, floor_y + 6, 0])
    stripes = VGroup(*[Line([x, floor_y, 0], [x, floor_y + 10, 0], stroke_color=c("#E6DCC8"), stroke_width=10) for x in np.arange(-width / 2, width / 2, 0.8)])
    floor = Rectangle(width=width, height=3, fill_color=c("#C8A27A"), fill_opacity=1, stroke_width=0).move_to([0, floor_y - 1.5, 0])
    boards = VGroup(*[Line([-width / 2, floor_y - k * 0.35, 0], [width / 2, floor_y - k * 0.35, 0], stroke_color=c("#B08A63"), stroke_width=2) for k in range(1, 8)])
    skirting = Rectangle(width=width, height=0.12, fill_color=c("#FFFFFF"), fill_opacity=1, stroke_color=P.INK_SOFT, stroke_width=1).move_to([0, floor_y + 0.06, 0])
    return VGroup(w, stripes, floor, boards, skirting)
