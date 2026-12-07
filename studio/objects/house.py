"""Параметрический дом в разрезе/фасаде, разобранный на этапы стройки.

Каждый этап — отдельная группа, чтобы сцены могли собирать дом
послойно, разбирать его или показывать только часть конструкции.
"""
from dataclasses import dataclass, field
from manim import (VGroup, Rectangle, Polygon, Line, RoundedRectangle, UP, DOWN, LEFT, RIGHT)

from ..style import P, S


@dataclass
class HouseSpec:
    width: float = 5.0            # ширина дома по фасаду
    wall_h: float = 2.25          # высота этажа (кратно block_h)
    block_w: float = 0.5
    block_h: float = 0.25
    found_h: float = 0.55         # высота ленты/плиты над подушкой
    found_depth: float = 0.35     # насколько фундамент заглублён ниже поверхности
    cushion_h: float = 0.25       # песчаная подушка
    slab_h: float = 0.18          # перекрытие
    roof_h: float = 1.7
    overhang: float = 0.45        # свес крыши
    # проёмы: (x_левый, x_правый, ряд_низ, ряд_верх) в координатах от левого края стены
    openings: list = field(default_factory=lambda: [
        (0.5, 1.5, 3, 7),   # окно
        (2.0, 3.0, 0, 8),   # дверь
        (3.5, 4.5, 3, 7),   # окно
    ])


def _row_blocks(x0, x1, y, spec, offset):
    """Кладка одного ряда блоков от x0 до x1 со смещением перевязки."""
    blocks = VGroup()
    x = x0 - offset
    while x < x1 - 1e-6:
        a, b = max(x, x0), min(x + spec.block_w, x1)
        if b - a > 0.05:
            r = Rectangle(width=b - a, height=spec.block_h,
                          fill_color=P.AERATED, fill_opacity=1,
                          stroke_color=P.INK_SOFT, stroke_width=S.OUTLINE_THIN)
            r.move_to([(a + b) / 2, y + spec.block_h / 2, 0])
            blocks.add(r)
        x += spec.block_w
    return blocks


class House(VGroup):
    """Дом. base — точка на поверхности земли под центром дома.

    Части (в порядке стройки):
      cushion, foundation, walls (VGroup рядов), slab, roof_frame, roof_cover,
      windows, door, insulation (наружный слой), finish (штукатурка)
    """

    def __init__(self, spec: HouseSpec = None, base=(0, -1.2, 0), **kw):
        super().__init__(**kw)
        s = self.spec = spec or HouseSpec()
        bx, by = base[0], base[1]
        left = bx - s.width / 2
        self.left, self.right = left, bx + s.width / 2

        # песчаная подушка и фундамент (заглублены)
        found_bottom = by - s.found_depth
        self.cushion = Rectangle(width=s.width + 0.5, height=s.cushion_h,
                                 fill_color=P.SAND, fill_opacity=1,
                                 stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        self.cushion.move_to([bx, found_bottom - s.cushion_h / 2, 0])
        self.foundation = Rectangle(width=s.width + 0.2, height=s.found_h,
                                    fill_color=P.CONCRETE, fill_opacity=1,
                                    stroke_color=P.INK, stroke_width=S.OUTLINE)
        self.foundation.move_to([bx, found_bottom + s.found_h / 2, 0])
        # арматура внутри фундамента (видна при «разрезе»)
        self.rebar = VGroup(*[
            Line([left + 0.05, found_bottom + h, 0], [self.right - 0.05, found_bottom + h, 0],
                 stroke_color=P.REBAR, stroke_width=3)
            for h in (0.12, s.found_h - 0.12)
        ])
        wall_y0 = found_bottom + s.found_h
        self.wall_y0 = wall_y0

        # стены: ряды блоков с перевязкой и проёмами
        rows = round(s.wall_h / s.block_h)
        self.walls = VGroup()
        for i in range(rows):
            y = wall_y0 + i * s.block_h
            segs, x = [], 0.0
            for (ox0, ox1, r0, r1) in sorted(s.openings):
                if r0 <= i < r1:
                    segs.append((x, ox0)); x = ox1
            segs.append((x, s.width))
            row = VGroup()
            for a, b in segs:
                row.add(_row_blocks(left + a, left + b, y, s, offset=(s.block_w / 2) * (i % 2)))
            self.walls.add(row)
        wall_top = wall_y0 + rows * s.block_h
        self.wall_top = wall_top

        # перекрытие
        self.slab = Rectangle(width=s.width + 0.1, height=s.slab_h,
                              fill_color=P.CONCRETE_DARK, fill_opacity=1,
                              stroke_color=P.INK, stroke_width=S.OUTLINE)
        self.slab.move_to([bx, wall_top + s.slab_h / 2, 0])
        roof_base = wall_top + s.slab_h

        # стропильная система (фасадный вид фермы)
        L, R = left - s.overhang, self.right + s.overhang
        apex = [bx, roof_base + s.roof_h, 0]
        wood = dict(stroke_color=P.WOOD_DARK, stroke_width=7)
        self.roof_frame = VGroup(
            Line([L, roof_base - 0.05, 0], apex, **wood),
            Line([R, roof_base - 0.05, 0], apex, **wood),
            Line([left, roof_base + 0.05, 0], [self.right, roof_base + 0.05, 0], **wood),
            Line([bx, roof_base, 0], apex, **wood),
            Line([bx - s.width / 4, roof_base, 0], [bx - s.width / 4 + 0.15, roof_base + s.roof_h * 0.5, 0], **wood),
            Line([bx + s.width / 4, roof_base, 0], [bx + s.width / 4 - 0.15, roof_base + s.roof_h * 0.5, 0], **wood),
        )
        # кровля
        t = 0.16
        self.roof_cover = VGroup(
            Polygon([L - 0.05, roof_base - 0.05, 0], [apex[0], apex[1] + t, 0],
                    [apex[0], apex[1] + t + 0.12, 0], [L - 0.2, roof_base + 0.07, 0]),
            Polygon([R + 0.05, roof_base - 0.05, 0], [apex[0], apex[1] + t, 0],
                    [apex[0], apex[1] + t + 0.12, 0], [R + 0.2, roof_base + 0.07, 0]),
        ).set_fill(P.ROOF, 1).set_stroke(P.ROOF_DARK, S.OUTLINE)
        gable = Polygon([left, roof_base, 0], [self.right, roof_base, 0], apex)
        gable.set_fill(P.WOOD, 1).set_stroke(P.INK, S.OUTLINE_THIN)
        self.gable = gable

        # окна и дверь в проёмах
        self.windows = VGroup()
        self.door = VGroup()
        self.opening_boxes = []   # (x0, x1, y0, y1, это_дверь)
        self.lintels = VGroup()   # перемычки над проёмами
        for (ox0, ox1, r0, r1) in s.openings:
            x0, x1 = left + ox0, left + ox1
            y0, y1 = wall_y0 + r0 * s.block_h, wall_y0 + r1 * s.block_h
            self.opening_boxes.append((x0, x1, y0, y1, r0 == 0))
            lt = Rectangle(width=(x1 - x0) + 0.5, height=s.block_h, fill_color=P.CONCRETE, fill_opacity=1,
                           stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
            lt.move_to([(x0 + x1) / 2, y1 + s.block_h / 2, 0])
            self.lintels.add(lt)
            w, h = x1 - x0, y1 - y0
            if r0 == 0:  # дверь
                d = RoundedRectangle(width=w - 0.08, height=h - 0.06, corner_radius=0.04,
                                     fill_color=P.WOOD_DARK, fill_opacity=1,
                                     stroke_color=P.INK, stroke_width=S.OUTLINE)
                d.move_to([(x0 + x1) / 2, (y0 + y1) / 2 - 0.03, 0])
                knob = Rectangle(width=0.06, height=0.06, fill_color=P.SUN, fill_opacity=1,
                                 stroke_width=0).move_to(d.get_right() + LEFT * 0.15)
                self.door.add(d, knob)
            else:
                frame = Rectangle(width=w, height=h, fill_color=P.GLASS, fill_opacity=1,
                                  stroke_color=P.PLASTER, stroke_width=6)
                frame.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
                cross = VGroup(Line(frame.get_top(), frame.get_bottom()),
                               Line(frame.get_left(), frame.get_right()))
                cross.set_stroke(P.PLASTER, 4)
                shine = Line(frame.get_corner(DOWN + LEFT) + [0.12, 0.15, 0],
                             frame.get_corner(DOWN + LEFT) + [0.3, 0.45, 0],
                             stroke_color="#FFFFFF", stroke_width=4, stroke_opacity=0.7)
                outline = Rectangle(width=w, height=h, stroke_color=P.INK,
                                    stroke_width=S.OUTLINE).move_to(frame)
                self.windows.add(VGroup(frame, cross, shine, outline))

        # наружное утепление и финишная отделка (поверх кладки)
        self.insulation = Rectangle(width=0.18, height=wall_top - wall_y0,
                                    fill_color=P.INSULATION, fill_opacity=1,
                                    stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        self.insulation.next_to([left, wall_y0, 0], LEFT, buff=0).align_to([0, wall_y0, 0], DOWN)

        self.add(self.cushion, self.foundation, self.rebar, self.walls, self.slab,
                 self.gable, self.roof_frame, self.roof_cover, self.windows, self.door)

    @property
    def stages(self):
        """Этапы стройки в порядке появления — для послойной сборки."""
        return [
            ("cushion", self.cushion),
            ("foundation", VGroup(self.foundation, self.rebar)),
            ("walls", self.walls),
            ("slab", self.slab),
            ("roof_frame", VGroup(self.gable, self.roof_frame)),
            ("roof_cover", self.roof_cover),
            ("openings", VGroup(self.windows, self.door)),
        ]
