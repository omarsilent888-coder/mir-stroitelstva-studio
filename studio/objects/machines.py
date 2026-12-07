"""Строительная техника студии. Все машины — в фирменном цвете P.MACHINE."""
import numpy as np
from manim import (VGroup, Rectangle, RoundedRectangle, Circle, Ellipse, Polygon, Line, Dot,
                   UP, DOWN, LEFT, RIGHT, ORIGIN, PI, Rotate, AnimationGroup, UpdateFromAlphaFunc, rate_functions)

from ..style import P, S


class Excavator(VGroup):
    """Гусеничный экскаватор, смотрит вправо. Опорная точка — низ гусениц.

    Подвижные части (шарниры):
      boom   — стрела, вращается вокруг self.boom_pivot
      stick  — рукоять, вокруг конца стрелы
      bucket — ковш, вокруг конца рукояти
    Используйте методы boom_to / stick_to / bucket_to для анимации.
    """

    def __init__(self, scale=1.0, **kw):
        super().__init__(**kw)
        ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE)
        # гусеница
        track = RoundedRectangle(width=3.0, height=0.55, corner_radius=0.27,
                                 fill_color=P.TIRE, fill_opacity=1, **ink)
        track.move_to(UP * 0.275)
        wheels = VGroup(*[Circle(radius=0.17, fill_color=P.METAL, fill_opacity=1, **ink)
                          .move_to([x, 0.275, 0]) for x in np.linspace(-1.15, 1.15, 5)])
        # поворотная платформа
        body = RoundedRectangle(width=2.6, height=0.75, corner_radius=0.08,
                                fill_color=P.MACHINE, fill_opacity=1, **ink)
        body.move_to(UP * (0.55 + 0.42) + LEFT * 0.15)
        counter = RoundedRectangle(width=0.5, height=0.62, corner_radius=0.1,
                                   fill_color=P.MACHINE_DARK, fill_opacity=1, **ink)
        counter.next_to(body, LEFT, buff=-0.15)
        cab = Polygon([-0.1, 1.33, 0], [0.95, 1.33, 0], [0.95, 2.35, 0], [0.25, 2.35, 0], [-0.1, 1.95, 0],
                      fill_color=P.MACHINE, fill_opacity=1, **ink)
        glass = Polygon([0.08, 1.45, 0], [0.82, 1.45, 0], [0.82, 2.22, 0], [0.32, 2.22, 0], [0.08, 1.92, 0],
                        fill_color=P.GLASS, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        exhaust = Rectangle(width=0.1, height=0.45, fill_color=P.TIRE, fill_opacity=1, **ink).move_to([-0.9, 1.55, 0])
        self.chassis = VGroup(track, wheels)
        self.cabin = VGroup(exhaust, counter, body, cab, glass)

        # рука: стрела + рукоять + ковш (в исходной позе)
        self.boom_pivot = np.array([1.05, 1.25, 0])
        boom_len, stick_len = 2.4, 1.7
        self.boom = Polygon([0, -0.13, 0], [boom_len, -0.11, 0], [boom_len, 0.11, 0], [boom_len * 0.45, 0.24, 0], [0, 0.13, 0],
                            fill_color=P.MACHINE, fill_opacity=1, **ink)
        self.stick = RoundedRectangle(width=stick_len, height=0.2, corner_radius=0.08,
                                      fill_color=P.MACHINE_DARK, fill_opacity=1, **ink)
        self.stick.move_to([stick_len / 2, 0, 0])
        self.bucket = Polygon([0, 0, 0], [0.15, -0.5, 0], [0.55, -0.62, 0], [0.62, -0.1, 0],
                              fill_color=P.METAL, fill_opacity=1, **ink)
        teeth = VGroup(*[Polygon([0.55 + d, -0.62 + d * 3, 0], [0.68 + d, -0.66 + d * 3, 0], [0.6 + d, -0.52 + d * 3, 0])
                         for d in (0, 0.03, 0.06)]).set_fill(P.INK, 1).set_stroke(width=0)
        self.bucket.add(teeth)
        # собираем с локальными «якорями»: стрела из (0,0), рукоять с конца стрелы и т.д.
        self._boom_len, self._stick_len = boom_len, stick_len
        self.boom_angle, self.stick_angle, self.bucket_angle = 0.0, 0.0, 0.0
        self._boom_anchor = Dot(radius=0.001).move_to([boom_len, 0, 0])
        self._stick_anchor = Dot(radius=0.001).move_to([stick_len, 0, 0])
        self.stick.add(self._stick_anchor)
        self.stick_group = VGroup(self.stick, self.bucket)
        self.bucket.shift(self._stick_anchor.get_center())
        self.boom.add(self._boom_anchor)
        self.arm = VGroup(self.boom, self.stick_group)
        self.stick_group.shift(self._boom_anchor.get_center())
        self.arm.shift(self.boom_pivot)
        # начальная поза: стрела вверх, рукоять вниз
        self._rot(self.arm, 40 * PI / 180, self.boom_pivot)
        self._rot(self.stick_group, -110 * PI / 180, self._boom_anchor.get_center())
        self._rot(self.bucket, -20 * PI / 180, self._stick_anchor.get_center())
        self.joint = joint = Circle(radius=0.11, fill_color=P.INK, fill_opacity=1, stroke_width=0).move_to(self.boom_pivot)
        self.add(self.chassis, self.arm, self.cabin, joint)
        self.scale(scale, about_point=ORIGIN)
        # «опорная» поза: от неё считаются углы pose()
        self._rest = self.arm.copy()
        self._rest_joint = self.joint.get_center().copy()
        self.angles = {"boom": 0.0, "stick": 0.0, "bucket": 0.0}

    @staticmethod
    def _rot(mob, angle, about):
        mob.rotate(angle, about_point=about)

    def _apply(self, boom, stick, bucket):
        self.arm.become(self._rest.copy().shift(self.joint.get_center() - self._rest_joint))
        d = PI / 180
        self.bucket.rotate(bucket * d, about_point=self._stick_anchor.get_center())
        self.stick_group.rotate(stick * d, about_point=self._boom_anchor.get_center())
        self.arm.rotate(boom * d, about_point=self.joint.get_center())

    def pose(self, boom=None, stick=None, bucket=None, **kw):
        """Плавный переход рукояти в позу (углы в градусах относительно исходной позы;
        + против часовой стрелки). Шарниры двигаются одновременно и согласованно."""
        a0 = dict(self.angles)
        a1 = {"boom": a0["boom"] if boom is None else boom,
              "stick": a0["stick"] if stick is None else stick,
              "bucket": a0["bucket"] if bucket is None else bucket}
        self.angles = a1

        def upd(m, t):
            self._apply(*[a0[k] + (a1[k] - a0[k]) * t for k in ("boom", "stick", "bucket")])
        kw.setdefault("rate_func", rate_functions.ease_in_out_sine)
        return UpdateFromAlphaFunc(self, upd, **kw)

    def bucket_tip(self):
        return self.bucket.get_vertices()[2]


def _track(width, height=0.45):
    ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE)
    t = RoundedRectangle(width=width, height=height, corner_radius=height / 2, fill_color=P.TIRE, fill_opacity=1, **ink)
    t.move_to(UP * height / 2)
    wheels = VGroup(*[Circle(radius=height * 0.3, fill_color=P.METAL, fill_opacity=1, **ink).move_to([x, height / 2, 0])
                      for x in np.linspace(-width / 2 + height / 2, width / 2 - height / 2, 4)])
    return VGroup(t, wheels)


def _wheel(r, x):
    ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE)
    return VGroup(Circle(radius=r, fill_color=P.TIRE, fill_opacity=1, **ink),
                  Circle(radius=r * 0.45, fill_color=P.METAL, fill_opacity=1, **ink)).move_to([x, r, 0])


class Bulldozer(VGroup):
    """Бульдозер, смотрит вправо, отвал спереди. Опорная точка — низ гусениц."""

    def __init__(self, scale=1.0, **kw):
        super().__init__(**kw)
        ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE)
        track = _track(2.4)
        body = RoundedRectangle(width=1.9, height=0.65, corner_radius=0.08, fill_color=P.MACHINE, fill_opacity=1, **ink).move_to([-0.1, 0.8, 0])
        cab = Polygon([-0.9, 1.1, 0], [0.1, 1.1, 0], [0.0, 1.95, 0], [-0.85, 1.95, 0], fill_color=P.MACHINE, fill_opacity=1, **ink)
        glass = Polygon([-0.75, 1.22, 0], [-0.05, 1.22, 0], [-0.12, 1.83, 0], [-0.72, 1.83, 0], fill_color=P.GLASS, fill_opacity=1,
                        stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        pipe = Rectangle(width=0.09, height=0.4, fill_color=P.TIRE, fill_opacity=1, **ink).move_to([0.55, 1.3, 0])
        arm = Line([0.7, 0.55, 0], [1.45, 0.45, 0], stroke_color=P.MACHINE_DARK, stroke_width=10)
        self.blade = Polygon([1.4, 0.0, 0], [1.65, 0.05, 0], [1.75, 0.95, 0], [1.45, 0.9, 0], fill_color=P.MACHINE_DARK, fill_opacity=1, **ink)
        self.add(track, arm, body, pipe, cab, glass, self.blade)
        self.scale(scale, about_point=ORIGIN)


class MixerTruck(VGroup):
    """Автобетоносмеситель, смотрит вправо. self.drum вращается (полосы двигаются через rotate_drum)."""

    def __init__(self, scale=1.0, **kw):
        super().__init__(**kw)
        ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE)
        chassis = Rectangle(width=4.0, height=0.25, fill_color=P.TIRE, fill_opacity=1, **ink).move_to([0, 0.55, 0])
        cab = Polygon([1.2, 0.65, 0], [2.1, 0.65, 0], [2.1, 1.35, 0], [1.85, 1.75, 0], [1.2, 1.75, 0], fill_color=P.MACHINE, fill_opacity=1, **ink)
        glass = Polygon([1.55, 1.15, 0], [2.0, 1.15, 0], [2.0, 1.35, 0], [1.82, 1.62, 0], [1.55, 1.62, 0], fill_color=P.GLASS, fill_opacity=1,
                        stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        self.drum = Ellipse(width=2.7, height=1.25, fill_color=P.METAL, fill_opacity=1, **ink).move_to([-0.35, 1.3, 0]).rotate(0.12)
        self.stripes = VGroup(*[Line([x - 0.18, 0.88, 0], [x + 0.18, 1.72, 0], stroke_color=P.MACHINE, stroke_width=8)
                                for x in np.linspace(-1.3, 0.6, 4)])
        self.stripes.rotate(0.12, about_point=self.drum.get_center())
        chute = Polygon([-1.75, 1.0, 0], [-1.55, 1.15, 0], [-2.2, 0.55, 0], [-2.35, 0.65, 0], fill_color=P.INK_SOFT,
                        fill_opacity=1, **ink)
        wheels = VGroup(_wheel(0.33, -1.4), _wheel(0.33, -0.65), _wheel(0.33, 1.6))
        self.chute = chute
        self.add(chassis, self.drum, self.stripes, cab, glass, chute, wheels)
        self.scale(scale, about_point=ORIGIN)

    def spin(self, mob=None):
        """Updater: полосы бегут по барабану, создавая ощущение вращения."""
        drum_c = self.drum.get_center()
        w = self.drum.width * 0.8
        base = [s.get_center()[0] for s in self.stripes]

        def upd(m, dt):
            for s in m.stripes:
                s.shift(RIGHT * dt * 0.6)
                if s.get_center()[0] > m.drum.get_center()[0] + w / 2:
                    s.shift(LEFT * w)
        return upd


class DrillRig(VGroup):
    """Буровая установка для изысканий: колёсное шасси + мачта + бур (self.bit — линия бура)."""

    def __init__(self, scale=1.0, **kw):
        super().__init__(**kw)
        ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE)
        body = RoundedRectangle(width=2.4, height=0.5, corner_radius=0.08, fill_color=P.MACHINE, fill_opacity=1, **ink).move_to([0, 0.75, 0])
        cab = Polygon([-1.2, 1.0, 0], [-0.45, 1.0, 0], [-0.45, 1.7, 0], [-1.0, 1.7, 0], [-1.2, 1.4, 0], fill_color=P.MACHINE, fill_opacity=1, **ink)
        glass = Polygon([-1.05, 1.12, 0], [-0.55, 1.12, 0], [-0.55, 1.6, 0], [-0.95, 1.6, 0], fill_color=P.GLASS, fill_opacity=1,
                        stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        mast = Rectangle(width=0.16, height=2.6, fill_color=P.MACHINE_DARK, fill_opacity=1, **ink).move_to([0.95, 2.3, 0])
        brace = Line([0.2, 1.0, 0], [0.9, 2.6, 0], stroke_color=P.MACHINE_DARK, stroke_width=6)
        self.bit_x = 0.95 * scale
        self.add(_wheel(0.3, -0.75), _wheel(0.3, 0.75), body, brace, mast, cab, glass)
        self.scale(scale, about_point=ORIGIN)


class VibroPlate(VGroup):
    """Виброплита с ручкой. Опорная точка — низ плиты."""

    def __init__(self, scale=1.0, **kw):
        super().__init__(**kw)
        ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE)
        plate = Rectangle(width=0.7, height=0.1, fill_color=P.METAL, fill_opacity=1, **ink).move_to([0, 0.05, 0])
        motor = RoundedRectangle(width=0.5, height=0.32, corner_radius=0.06, fill_color=P.MACHINE, fill_opacity=1, **ink).move_to([0, 0.28, 0])
        handle = Line([-0.1, 0.35, 0], [-0.75, 1.0, 0], stroke_color=P.INK, stroke_width=5)
        grip = Line([-0.85, 0.95, 0], [-0.65, 1.08, 0], stroke_color=P.INK, stroke_width=9)
        self.add(handle, grip, plate, motor)
        self.scale(scale, about_point=ORIGIN)
