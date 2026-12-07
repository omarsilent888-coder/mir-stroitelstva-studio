"""Персонажи. Простая плоская стилистика, единая для всех выпусков."""
from manim import (VGroup, Circle, RoundedRectangle, Line, Polygon, Rectangle, Arc,
                   UP, DOWN, LEFT, RIGHT, ORIGIN, PI)

from ..style import P, S, c

ROLE_COLORS = {
    "builder": (c("#F2A541"), c("#3D5A80")),    # каска/куртка, штаны
    "engineer": (c("#FFFFFF"), c("#2B2D42")),
    "architect": (c("#EF476F"), c("#5C5F77")),
    "owner": (c("#06D6A0"), c("#3D5A80")),
}


class Person(VGroup):
    """Человек ростом height (опорная точка — ступни). role: builder|engineer|architect|owner.

    Части: head, body, legs, arms, hat (каска у builder/engineer).
    """

    def __init__(self, height=1.6, role="owner", **kw):
        super().__init__(**kw)
        top, bottom = ROLE_COLORS.get(role, ROLE_COLORS["owner"])
        k = height / 1.6
        ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        self.legs = VGroup(
            RoundedRectangle(width=0.16, height=0.62, corner_radius=0.06, fill_color=bottom, fill_opacity=1, **ink).move_to([-0.1, 0.31, 0]),
            RoundedRectangle(width=0.16, height=0.62, corner_radius=0.06, fill_color=bottom, fill_opacity=1, **ink).move_to([0.1, 0.31, 0]),
        )
        self.body = RoundedRectangle(width=0.5, height=0.58, corner_radius=0.14, fill_color=top if role != "engineer" else c("#4EA8DE"),
                                     fill_opacity=1, **ink).move_to([0, 0.88, 0])
        self.arms = VGroup(
            RoundedRectangle(width=0.13, height=0.5, corner_radius=0.06, fill_color=self.body.get_fill_color(), fill_opacity=1, **ink).move_to([-0.31, 0.86, 0]),
            RoundedRectangle(width=0.13, height=0.5, corner_radius=0.06, fill_color=self.body.get_fill_color(), fill_opacity=1, **ink).move_to([0.31, 0.86, 0]),
        )
        self.head = Circle(radius=0.17, fill_color=c("#F1C27D"), fill_opacity=1, **ink).move_to([0, 1.38, 0])
        self.add(self.legs, self.arms, self.body, self.head)
        if role in ("builder", "engineer"):
            self.hat = VGroup(
                Arc(radius=0.19, start_angle=0, angle=PI, fill_color=top if role == "builder" else P.PAPER, fill_opacity=1, **ink),
                Line([-0.25, 0, 0], [0.25, 0, 0], stroke_color=P.INK, stroke_width=3),
            ).move_to([0, 1.5, 0])
            self.add(self.hat)
        self.scale(k, about_point=ORIGIN)
