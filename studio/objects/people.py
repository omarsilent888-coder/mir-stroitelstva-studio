"""Персонажи. Простая плоская стилистика, единая для всех выпусков.

Персонаж умеет двигаться: ходить, показывать рукой, махать, удивляться,
работать инструментом. Каждое движение — обычная анимация Manim:

    bob = Person(1.6, "builder", tool="shovel").move_to(..., aligned_edge=DOWN)
    self.play(bob.walk_to(3.0, run_time=2))
    self.play(bob.gesture("point", run_time=1.2))
    self.play(bob.work(run_time=3))        # копает / кладёт / забивает — по инструменту
"""
import numpy as np
from manim import (VGroup, Ellipse, Circle, RoundedRectangle, Line, Polygon, Rectangle, Arc, Dot,
                   UP, DOWN, LEFT, RIGHT, ORIGIN, PI, UpdateFromAlphaFunc, rate_functions)

from ..style import P, S, c

ROLE_COLORS = {
    "builder": (c("#F2A541"), c("#3D5A80")),    # каска/куртка, штаны
    "engineer": (c("#FFFFFF"), c("#2B2D42")),
    "architect": (c("#EF476F"), c("#5C5F77")),
    "owner": (c("#06D6A0"), c("#3D5A80")),
}
SKIN = c("#F1C27D")

# опорные точки в «эталонных» координатах (рост 1.6, ступни в начале координат)
SHOULDER_L, SHOULDER_R = np.array([-0.27, 1.08, 0]), np.array([0.27, 1.08, 0])
HIP_L, HIP_R = np.array([-0.1, 0.6, 0]), np.array([0.1, 0.6, 0])
NECK = np.array([0, 1.18, 0])


def _tool(kind, ink):
    """Инструмент в правой руке (висит из кисти, кисть в точке (0.31, 0.62))."""
    hand = np.array([0.31, 0.64, 0])
    if kind == "shovel":
        shaft = Line(hand + [0, 0.25, 0], hand + [0, -0.55, 0], stroke_color=P.WOOD_DARK, stroke_width=5)
        blade = Polygon(hand + [-0.11, -0.52, 0], hand + [0.11, -0.52, 0], hand + [0.09, -0.8, 0], hand + [0, -0.86, 0],
                        hand + [-0.09, -0.8, 0], fill_color=P.METAL, fill_opacity=1, **ink)
        return VGroup(shaft, blade)
    if kind == "trowel":
        handle = Line(hand + [0, 0.05, 0], hand + [0, -0.12, 0], stroke_color=P.WOOD_DARK, stroke_width=6)
        blade = Polygon(hand + [0, -0.12, 0], hand + [0.16, -0.2, 0], hand + [0, -0.38, 0], hand + [-0.16, -0.2, 0],
                        fill_color=P.METAL, fill_opacity=1, **ink)
        return VGroup(handle, blade)
    if kind == "hammer":
        handle = Line(hand + [0, 0.05, 0], hand + [0, -0.32, 0], stroke_color=P.WOOD_DARK, stroke_width=5)
        head = Rectangle(width=0.22, height=0.09, fill_color=P.METAL, fill_opacity=1, **ink).move_to(hand + [0.03, -0.34, 0])
        return VGroup(handle, head)
    if kind == "plan":   # свёрнутый чертёж / планшет
        return RoundedRectangle(width=0.3, height=0.22, corner_radius=0.03, fill_color=P.PAPER, fill_opacity=1,
                                **ink).move_to(hand + [0.05, -0.08, 0])
    if kind == "level":  # строительный уровень
        bar = Rectangle(width=0.6, height=0.08, fill_color=c("#FFD23F"), fill_opacity=1, **ink).move_to(hand + [0.15, -0.05, 0])
        bubble = Rectangle(width=0.1, height=0.05, fill_color=c("#9BE564"), fill_opacity=1, stroke_width=0).move_to(bar)
        return VGroup(bar, bubble)
    return None


class Person(VGroup):
    """Человек ростом height (опорная точка — ступни). role: builder|engineer|architect|owner.
    tool: None|shovel|trowel|hammer|plan|level. facing: 1 — смотрит вправо, -1 — влево.

    Части: head (с лицом), body, legs, arms (arms[1] — правая рука с инструментом), hat.
    """

    def __init__(self, height=1.6, role="owner", tool=None, facing=1, **kw):
        super().__init__(**kw)
        top, bottom = ROLE_COLORS.get(role, ROLE_COLORS["owner"])
        self.k = height / 1.6
        self.tool_kind = tool
        ink = dict(stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
        jacket = top if role != "engineer" else c("#4EA8DE")
        self.legs = VGroup(*[
            RoundedRectangle(width=0.16, height=0.62, corner_radius=0.06, fill_color=bottom, fill_opacity=1, **ink)
            .move_to([x, 0.31, 0]) for x in (-0.1, 0.1)])
        self.body = RoundedRectangle(width=0.5, height=0.58, corner_radius=0.14, fill_color=jacket, fill_opacity=1, **ink).move_to([0, 0.88, 0])
        arm = lambda x: VGroup(
            RoundedRectangle(width=0.13, height=0.5, corner_radius=0.06, fill_color=jacket, fill_opacity=1, **ink).move_to([x, 0.86, 0]),
            Circle(radius=0.06, fill_color=SKIN, fill_opacity=1, **ink).move_to([x, 0.62, 0]))
        self.arms = VGroup(arm(-0.31), arm(0.31))
        t = _tool(tool, ink)
        if t is not None:
            self.arms[1].add_to_back(t)
        head = Circle(radius=0.17, fill_color=SKIN, fill_opacity=1, **ink).move_to([0, 1.38, 0])
        eyes = VGroup(Dot([0.0, 1.385, 0], radius=0.022, color=P.INK), Dot([0.1, 1.385, 0], radius=0.022, color=P.INK))
        self.mouth = Arc(radius=0.05, start_angle=-PI * 0.85, angle=PI * 0.7, stroke_color=P.INK, stroke_width=1.6).move_to([0.06, 1.3, 0])
        self.head = VGroup(head, eyes, self.mouth)
        parts = [self.legs, self.arms[0], self.body, self.arms[1], self.head]
        if role in ("builder", "engineer"):
            self.hat = VGroup(
                Arc(radius=0.19, start_angle=0, angle=PI, fill_color=top if role == "builder" else P.PAPER, fill_opacity=1, **ink),
                Line([-0.25, 0, 0], [0.27, 0, 0], stroke_color=P.INK, stroke_width=3),
            ).move_to([0.01, 1.565, 0])
            self.head.add(self.hat)
        self.marker = Dot(ORIGIN, radius=0.001, fill_opacity=0, stroke_width=0)   # точка ступней
        self.shadow = Ellipse(width=0.7, height=0.11, fill_color=P.INK, fill_opacity=0.18, stroke_width=0)
        self.add(self.shadow, *parts, self.marker)
        self._rest = self.copy()
        self.facing = facing
        self.pose_state = dict(la=0.0, ra=0.0, ll=0.0, rl=0.0, head=0.0, lift=0.0, lean=0.0)
        self._apply()

    # --- внутреннее: собрать позу из эталона ---------------------------------
    @property
    def anchor(self):
        """Точка между ступнями (следует за move_to/shift)."""
        return self.marker.get_center()

    def _apply(self, **pose):
        st = dict(self.pose_state); st.update(pose)
        anchor = self.anchor.copy()
        fresh = self._rest.copy()
        legs, arm_l, body, arm_r, head = fresh.submobjects[1:6]
        legs[0].rotate(st["ll"], about_point=HIP_L)
        legs[1].rotate(st["rl"], about_point=HIP_R)
        arm_l.rotate(st["la"], about_point=SHOULDER_L)
        arm_r.rotate(st["ra"], about_point=SHOULDER_R)
        head.rotate(st["head"], about_point=NECK)
        self._face(head, st)
        if st["lean"]:
            VGroup(arm_l, body, arm_r, head).rotate(st["lean"], about_point=np.array([0, 0.6, 0]))
        VGroup(legs, arm_l, body, arm_r, head).shift(UP * st["lift"])
        if self.facing == -1:
            fresh.stretch(-1, 0, about_point=ORIGIN)
        fresh.scale(self.k, about_point=ORIGIN).shift(anchor)
        self.become(fresh)
        self.pose_state = st
        return self

    def _face(self, head, st):
        """Мимика (переопределяется у героя): рот, моргание."""

    def face(self, direction):
        """Повернуть лицом вправо (1) или влево (-1) — мгновенно."""
        if direction != self.facing:
            self.facing = direction
            self._apply()
        return self

    # --- анимации --------------------------------------------------------------
    def _anim(self, fn, run_time, rate_func=rate_functions.linear):
        start = dict(self.pose_state)

        def upd(m, a):
            m._apply(**fn(a, start))
        # suspend_mobject_updating=False: пока идёт жест, продолжают работать моргание и речь
        return UpdateFromAlphaFunc(self, upd, run_time=run_time, rate_func=rate_func, suspend_mobject_updating=False)

    def walk_to(self, x, run_time=2.0, steps_per_sec=2.2):
        """Идти по горизонтали к координате x (ступни), с шагом и покачиванием."""
        x0 = float(self.anchor[0])
        direction = 1 if x >= x0 else -1
        self.face(direction)
        state = {"prev": 0.0}

        def fn(a, s):
            ease = rate_functions.smooth(a)
            ph = 2 * PI * steps_per_sec * run_time * a
            amp = 0.42 * min(1, a * 6, (1 - a) * 6)
            dx = (x - x0) * (ease - state["prev"])
            state["prev"] = ease
            self.shift(RIGHT * dx)
            return dict(ll=amp * np.sin(ph), rl=-amp * np.sin(ph), la=-0.6 * amp * np.sin(ph),
                        ra=0.6 * amp * np.sin(ph), lift=0.03 * abs(np.sin(ph)), lean=-0.05 * min(1, a * 6, (1 - a) * 6))
        return self._anim(fn, run_time)

    @staticmethod
    def gesture_pose(kind, a):
        """Поза жеста в момент a (0..1): point, wave, surprise, shrug, think, nod, cheer."""
        h = min(1, a / 0.2, (1 - a) / 0.2)
        if kind == "point":
            return dict(ra=1.75 * h, la=0, head=0.08 * h)
        if kind == "point_down":
            return dict(ra=0.9 * h, la=0, head=-0.15 * h)
        if kind == "wave":
            return dict(ra=2.6 * h + 0.35 * h * np.sin(2 * PI * 3 * a), head=0.06 * h)
        if kind == "surprise":
            return dict(la=-2.4 * h, ra=2.4 * h, lift=0.12 * np.sin(PI * min(1, a / 0.35)) if a < 0.35 else 0, head=-0.1 * h)
        if kind == "shrug":
            return dict(la=-0.9 * h, ra=0.9 * h, head=0.15 * h * np.sin(2 * PI * a))
        if kind == "think":
            return dict(ra=2.8 * h, head=-0.12 * h, lean=0.03 * h)
        if kind == "nod":
            return dict(head=-0.18 * np.sin(2 * PI * 2 * a) * h)
        if kind == "cheer":
            return dict(la=-2.7 * h, ra=2.7 * h, lift=0.1 * abs(np.sin(2 * PI * 2 * a)) * h)
        if kind == "explain":   # «объясняет»: руки в стороны и обратно
            return dict(la=-0.7 * h * (0.6 + 0.4 * np.sin(2 * PI * 2 * a)), ra=0.9 * h * (0.6 + 0.4 * np.sin(2 * PI * 2 * a + 1)))
        if kind == "no":        # покачать головой
            return dict(head=0.15 * np.sin(2 * PI * 3 * a) * h, ra=0.5 * h)
        if kind == "thumb":     # «класс»
            return dict(ra=2.2 * h, head=0.05 * h)
        return {}

    def gesture(self, kind="point", run_time=1.2):
        """Жест как анимация (см. gesture_pose)."""
        return self._anim(lambda a, s: self.gesture_pose(kind, a), run_time)

    def work(self, run_time=3.0, speed=1.0):
        """Работа инструментом: лопата — копать, мастерок — класть, молоток — забивать."""
        kind = self.tool_kind or "hammer"
        rate = {"shovel": 0.9, "trowel": 1.3, "hammer": 2.2, "level": 0.5, "plan": 0.6}.get(kind, 1.2) * speed

        def fn(a, s):
            ph = 2 * PI * rate * run_time * a
            h = min(1, a / 0.1, (1 - a) / 0.1)
            if kind == "shovel":
                return dict(ra=(0.6 + 0.5 * np.sin(ph)) * h, la=(0.9 + 0.4 * np.sin(ph)) * h,
                            lean=(-0.25 - 0.12 * np.sin(ph)) * h, rl=0.15 * h, ll=-0.15 * h)
            if kind == "hammer":
                return dict(ra=(1.4 + 0.9 * max(0, np.sin(ph))) * h, la=0.3 * h, lean=-0.08 * h)
            if kind == "trowel":
                return dict(ra=(1.0 + 0.35 * np.sin(ph)) * h, la=0.4 * h, lean=-0.18 * h)
            return dict(ra=(1.2 + 0.1 * np.sin(ph)) * h, head=0.05 * np.sin(ph) * h)
        return self._anim(fn, run_time)

    def rest(self, run_time=0.4):
        """Вернуться в спокойную позу."""
        def fn(a, s):
            return {k: v * (1 - rate_functions.smooth(a)) for k, v in s.items() if k not in ("mouth", "blink")}
        return self._anim(fn, run_time)
