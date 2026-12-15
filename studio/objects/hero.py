"""Постоянный герой канала — парень-строитель, который ведёт зрителя по стройке.

Три варианта внешности (look):
  "misha" — Миша: оранжевая каска со значком-домиком, рыжий чуб, веснушки,
            бирюзовая футболка, синий комбинезон, рулетка на поясе;
  "kostya" — Костя: синяя каска, тёмная борода, клетчатая рубашка, джинсы, пояс с инструментом;
  "tyoma" — Тёма: белая каска, круглые очки, салатовый жилет со светоотражающими полосами,
            карандаш за ухом.

Герой умеет всё, что Person (walk_to, gesture, work, rest), и вдобавок:
    hero.alive(scene)   — моргает и шевелит губами точно по словам диктора текущего бита.
"""
import numpy as np
from manim import (VGroup, Circle, Ellipse, RoundedRectangle, Rectangle, Line, Polygon, Arc, Dot,
                   ArcBetweenPoints, ORIGIN, UP, DOWN, LEFT, RIGHT, PI)

from ..style import P, c
from .people import Person

SKIN = c("#F4C79A")
INK = dict(stroke_color=P.INK, stroke_width=2.2)

LOOKS = {
    "misha": dict(name="Миша", helmet=c("#FF8A1F"), shirt=c("#2EC4B6"), pants=c("#2B4C7E"), hair=c("#C4572B"),
                  shoes=c("#3A3A3A"), overalls=True, freckles=True),
    "kostya": dict(name="Костя", helmet=c("#3A86FF"), shirt=c("#D64545"), pants=c("#46618C"), hair=c("#4A3426"),
                   shoes=c("#5A3E2B"), plaid=True, beard=True, belt=True),
    "tyoma": dict(name="Тёма", helmet=c("#F7F7F2"), shirt=c("#8D99AE"), pants=c("#2F3E46"), hair=c("#2B2118"),
                  shoes=c("#2B2B2B"), vest=c("#B5E61D"), glasses=True, pencil=True),
    # «как большинство строителей»: спецовка, светоотражающие полосы, перчатки
    "seryoga": dict(name="Серёга", helmet=c("#FFC93C"), shirt=c("#F26B1D"), pants=c("#3B4048"), hair=c("#5B4636"),
                    shoes=c("#2B2B2B"), jacket_stripes=True, knee=c("#F26B1D"), gloves=c("#D9D4C7"), stubble=True),
    "ivanych": dict(name="Иваныч", helmet=c("#F7F7F2"), shirt=c("#24395C"), pants=c("#24395C"), hair=c("#A7A9AC"),
                    shoes=c("#2B2B2B"), yoke=c("#F28C28"), mustache=True, belly=True),
    "sanya": dict(name="Саня", helmet=c("#E63946"), shirt=c("#4A4E55"), pants=c("#2F3237"), hair=c("#2B2118"),
                  shoes=c("#3A2A1E"), vest=c("#FF7A00"), gloves=c("#F2C94C"), beard_short=True),
}


class Face(VGroup):
    """Голова героя: лицо, глаза, рот (закрытый/открытый), каска. Атрибуты переживают copy()."""


class Hero(Person):
    def __init__(self, height=1.8, look="misha", tool=None, facing=1, **kw):
        VGroup.__init__(self, **kw)
        L = LOOKS[look]
        self.look, self.name = look, L["name"]
        self.k = height / 1.8
        self.tool_kind = tool

        # ноги и ботинки
        legs = VGroup()
        for x in (-0.1, 0.1):
            leg = VGroup(
                RoundedRectangle(width=0.18, height=0.58, corner_radius=0.07, fill_color=L["pants"], fill_opacity=1, **INK)
                .move_to([x, 0.33, 0]),
                RoundedRectangle(width=0.27, height=0.12, corner_radius=0.06, fill_color=L["shoes"], fill_opacity=1, **INK)
                .move_to([x + 0.04, 0.06, 0]))
            legs.add(leg)

        # туловище
        bw = 0.66 if L.get("belly") else 0.58
        body = VGroup(RoundedRectangle(width=bw, height=0.66, corner_radius=0.2 if L.get("belly") else 0.18, fill_color=L["shirt"], fill_opacity=1, **INK)
                      .move_to([0, 0.9, 0]))
        if L.get("plaid"):
            for y in (0.74, 0.9, 1.06):
                body.add(Line([-0.27, y, 0], [0.27, y, 0], stroke_color=c("#7A1F1F"), stroke_width=3, stroke_opacity=0.55))
            for x in (-0.12, 0.05, 0.2):
                body.add(Line([x, 0.6, 0], [x, 1.2, 0], stroke_color=c("#7A1F1F"), stroke_width=3, stroke_opacity=0.55))
        if L.get("overalls"):
            body.add(RoundedRectangle(width=0.5, height=0.32, corner_radius=0.08, fill_color=L["pants"], fill_opacity=1, **INK)
                     .move_to([0, 0.73, 0]),
                     Rectangle(width=0.3, height=0.2, fill_color=L["pants"], fill_opacity=1, **INK).move_to([0.02, 0.93, 0]),
                     Line([-0.13, 1.02, 0], [-0.2, 1.2, 0], stroke_color=L["pants"], stroke_width=7),
                     Line([0.17, 1.02, 0], [0.2, 1.2, 0], stroke_color=L["pants"], stroke_width=7),
                     Dot([-0.12, 1.0, 0], radius=0.025, color=c("#FFD23F")), Dot([0.16, 1.0, 0], radius=0.025, color=c("#FFD23F")),
                     # рулетка на поясе
                     RoundedRectangle(width=0.15, height=0.13, corner_radius=0.03, fill_color=c("#FFD23F"), fill_opacity=1, **INK)
                     .move_to([-0.22, 0.68, 0]))
        if L.get("jacket_stripes"):
            body.add(*[Line([-0.28, y, 0], [0.28, y, 0], stroke_color=c("#E6E6E6"), stroke_width=7) for y in (0.78, 0.9)],
                     Line([0, 0.58, 0], [0, 1.2, 0], stroke_color=P.INK, stroke_width=1.6))
        if L.get("yoke"):
            body.add(Polygon([-0.31, 1.06, 0], [0.31, 1.06, 0], [0.26, 1.2, 0], [-0.26, 1.2, 0]).set_fill(L["yoke"], 1).set_stroke(P.INK, 2),
                     Line([-0.32, 0.72, 0], [0.32, 0.72, 0], stroke_color=c("#E6E6E6"), stroke_width=6),
                     Line([0, 0.58, 0], [0, 1.06, 0], stroke_color=P.INK, stroke_width=1.6),
                     Rectangle(width=0.14, height=0.12, fill_color=L["shirt"], fill_opacity=1, **INK).move_to([0.14, 0.95, 0]))
        if L.get("knee"):
            for leg in legs:
                leg.add(Rectangle(width=0.18, height=0.07, fill_color=L["knee"], fill_opacity=1, stroke_width=0)
                        .move_to([leg[0].get_center()[0], 0.36, 0]))
        if L.get("vest"):
            vest = VGroup(Polygon([-0.29, 0.6, 0], [-0.06, 0.6, 0], [-0.06, 1.12, 0], [-0.22, 1.2, 0], [-0.29, 1.05, 0]),
                          Polygon([0.29, 0.6, 0], [0.08, 0.6, 0], [0.08, 1.12, 0], [0.22, 1.2, 0], [0.29, 1.05, 0])
                          ).set_fill(L["vest"], 1).set_stroke(P.INK, 2.2)
            stripes = VGroup(*[Line([sx * 0.07, y, 0], [sx * 0.28 * bw / 0.58, y, 0], stroke_color=c("#E8E8E8"), stroke_width=6)
                               for sx in (-1, 1) for y in (0.75, 0.88)])
            body.add(vest, stripes)
        if L.get("belt"):
            body.add(Rectangle(width=0.58, height=0.08, fill_color=c("#6B4226"), fill_opacity=1, **INK).move_to([0, 0.62, 0]),
                     Line([0.24, 0.6, 0], [0.3, 0.38, 0], stroke_color=c("#8B5A2B"), stroke_width=5),
                     Rectangle(width=0.14, height=0.06, fill_color=P.METAL, fill_opacity=1, **INK).move_to([0.3, 0.38, 0]))

        # руки
        def arm(x):
            return VGroup(
                RoundedRectangle(width=0.15, height=0.5, corner_radius=0.07, fill_color=L["shirt"], fill_opacity=1, **INK)
                .move_to([x, 0.86, 0]),
                Circle(radius=0.08 if L.get("gloves") else 0.075, fill_color=L.get("gloves", SKIN), fill_opacity=1, **INK)
                .move_to([x, 0.6, 0]))
        ax = 0.37 if L.get("belly") else 0.33
        arm_l, arm_r = arm(-ax), arm(ax)
        if L.get("jacket_stripes"):
            for a in (arm_l, arm_r):
                a.add(Line(a[0].get_left() + DOWN * 0.12, a[0].get_right() + DOWN * 0.12, stroke_color=c("#E6E6E6"), stroke_width=6))
        from .people import _tool
        t = _tool(tool, INK)
        if t is not None:
            arm_r.add_to_back(t)

        # голова
        hc = np.array([0, 1.47, 0])
        R = 0.3
        head = Face()
        head.ear = Circle(radius=0.07, fill_color=SKIN, fill_opacity=1, **INK).move_to(hc + [-0.25, -0.02, 0])
        head.skull = Circle(radius=R, fill_color=SKIN, fill_opacity=1, **INK).move_to(hc)
        hair_parts = VGroup(Polygon(hc + [-0.29, 0.05, 0], hc + [-0.1, 0.12, 0], hc + [-0.22, -0.1, 0], hc + [-0.3, -0.06, 0])
                            .set_fill(L["hair"], 1).set_stroke(width=0))
        if look == "misha":   # рыжий чуб из-под каски
            hair_parts.add(Polygon(hc + [0.0, 0.16, 0], hc + [0.27, 0.13, 0], hc + [0.2, 0.06, 0], hc + [0.1, 0.1, 0],
                                   hc + [0.02, 0.07, 0]).set_fill(L["hair"], 1).set_stroke(P.INK, 1.6))
        head.hair = hair_parts
        eyes = VGroup()
        for ex in (0.0, 0.15):
            white = Ellipse(width=0.12, height=0.15, fill_color=c("#FFFFFF"), fill_opacity=1, stroke_color=P.INK, stroke_width=1.8
                            ).move_to(hc + [ex, 0.02, 0])
            pupil = Circle(radius=0.033, fill_color=P.INK, fill_opacity=1, stroke_width=0).move_to(hc + [ex + 0.018, 0.0, 0])
            shine = Circle(radius=0.011, fill_color=c("#FFFFFF"), fill_opacity=1, stroke_width=0).move_to(hc + [ex + 0.03, 0.015, 0])
            eyes.add(VGroup(white, pupil, shine))
        head.eyes = eyes
        head.brows = VGroup(*[Line(hc + [ex - 0.05, 0.12, 0], hc + [ex + 0.05, 0.13, 0], stroke_color=L["hair"] if look != "tyoma" else P.INK,
                                   stroke_width=4) for ex in (0.0, 0.15)])
        head.nose = Ellipse(width=0.07, height=0.06, fill_color=c("#E8A97E"), fill_opacity=1, stroke_width=0).move_to(hc + [0.1, -0.06, 0])
        mc = hc + [0.08, -0.15, 0]
        head.mouth_c = ArcBetweenPoints(mc + [-0.07, 0.01, 0], mc + [0.07, 0.01, 0], angle=PI * 0.55, stroke_color=P.INK, stroke_width=2.6)
        head.mouth_o = VGroup(Ellipse(width=0.13, height=0.11, fill_color=c("#5A1E1E"), fill_opacity=1, stroke_color=P.INK, stroke_width=2),
                              Ellipse(width=0.07, height=0.035, fill_color=c("#E76F6F"), fill_opacity=1, stroke_width=0).shift(DOWN * 0.03)
                              ).move_to(mc + [0, -0.01, 0])
        head.extra = VGroup()
        if L.get("freckles"):
            head.extra.add(*[Dot(hc + p, radius=0.011, color=c("#C97B4A")) for p in ([0.0, -0.06, 0], [0.04, -0.08, 0], [0.19, -0.07, 0], [0.23, -0.05, 0])])
        if L.get("beard"):
            head.extra.add(Polygon(hc + [-0.24, -0.05, 0], hc + [-0.1, -0.08, 0], hc + [0.28, -0.08, 0], hc + [0.24, -0.22, 0],
                                   hc + [0.05, -0.33, 0], hc + [-0.15, -0.27, 0]).set_fill(L["hair"], 1).set_stroke(P.INK, 1.6))
            mc2 = mc + [0, 0.01, 0]
            head.mouth_c.move_to(mc2).set_stroke(c("#F4C79A"), 3)
            head.mouth_o.move_to(mc2)
        if L.get("stubble"):
            head.extra.add(Polygon(hc + [-0.22, -0.08, 0], hc + [0.28, -0.08, 0], hc + [0.22, -0.22, 0], hc + [0.05, -0.29, 0],
                                   hc + [-0.15, -0.24, 0]).set_fill(c("#8A7A6A"), 0.35).set_stroke(width=0))
        if L.get("beard_short"):
            head.extra.add(Polygon(hc + [-0.24, -0.04, 0], hc + [-0.14, -0.1, 0], hc + [0.28, -0.1, 0], hc + [0.24, -0.2, 0],
                                   hc + [0.06, -0.3, 0], hc + [-0.16, -0.24, 0]).set_fill(L["hair"], 1).set_stroke(P.INK, 1.4))
            head.mouth_c.set_stroke(c("#F4C79A"), 3)
        if L.get("mustache"):
            mc_ = hc + [0.08, -0.105, 0]
            head.extra.add(Polygon(mc_ + [-0.11, -0.02, 0], mc_ + [-0.05, 0.03, 0], mc_ + [0, 0.015, 0], mc_ + [0.05, 0.03, 0],
                                   mc_ + [0.11, -0.02, 0], mc_ + [0, -0.005, 0]).set_fill(L["hair"], 1).set_stroke(P.INK, 1.4))
            head.brows.set_stroke(L["hair"], 5)
        if L.get("glasses"):
            head.extra.add(*[Circle(radius=0.085, stroke_color=P.INK, stroke_width=3).move_to(hc + [ex, 0.02, 0]) for ex in (0.0, 0.15)],
                           Line(hc + [0.065, 0.03, 0], hc + [0.085, 0.03, 0], stroke_color=P.INK, stroke_width=3),
                           Line(hc + [-0.085, 0.03, 0], hc + [-0.24, 0.06, 0], stroke_color=P.INK, stroke_width=3))
        if L.get("pencil"):
            head.extra.add(Polygon(hc + [-0.33, 0.1, 0], hc + [-0.18, -0.06, 0], hc + [-0.15, -0.03, 0], hc + [-0.3, 0.13, 0])
                           .set_fill(c("#FFD23F"), 1).set_stroke(P.INK, 1.5))
        # каска
        hel = L["helmet"]
        dome = Arc(radius=R + 0.04, start_angle=0, angle=PI, fill_color=hel, fill_opacity=1, **INK).move_to(hc + [0.01, 0.27, 0])
        brim = RoundedRectangle(width=0.76, height=0.07, corner_radius=0.035, fill_color=hel, fill_opacity=1, **INK
                                ).move_to(hc + [0.06, 0.13, 0])
        ridge = Line(hc + [-0.02, 0.42, 0], hc + [0.04, 0.15, 0], stroke_color=c("#FFFFFF"), stroke_width=4, stroke_opacity=0.6)
        head.hat = VGroup(dome, ridge, brim)
        if look == "misha":   # фирменный значок: домик
            badge = VGroup(Circle(radius=0.075, fill_color=c("#FFFFFF"), fill_opacity=1, stroke_color=P.INK, stroke_width=1.5),
                           Polygon([-0.04, -0.035, 0], [0.04, -0.035, 0], [0.04, 0.01, 0], [0, 0.045, 0], [-0.04, 0.01, 0])
                           .set_fill(c("#FF8A1F"), 1).set_stroke(P.INK, 1)).move_to(hc + [0.13, 0.27, 0])
            head.hat.add(badge)
        head.add(head.ear, head.skull, head.hair, head.extra, head.eyes, head.brows, head.nose, head.mouth_c, head.mouth_o, head.hat)

        self.legs, self.arms, self.body, self.head = legs, VGroup(arm_l, arm_r), body, head
        self.mouth = head.mouth_c
        self.marker = Dot(ORIGIN, radius=0.001, fill_opacity=0, stroke_width=0)
        self.shadow = Ellipse(width=0.8, height=0.12, fill_color=P.INK, fill_opacity=0.18, stroke_width=0)
        self.add(self.shadow, legs, arm_l, body, arm_r, head, self.marker)
        # Person строит позу относительно эталона роста 1.6 — подгоняем масштаб
        self._rest = self.copy()
        self.facing = facing
        self.pose_state = dict(la=0.0, ra=0.0, ll=0.0, rl=0.0, head=0.0, lift=0.0, lean=0.0, mouth=0.0, blink=0.0, brow=0.0)
        self._apply()

    # --- мимика ------------------------------------------------------------------
    def _face(self, head, st):
        m, bl, br = st.get("mouth", 0), st.get("blink", 0), st.get("brow", 0)
        head.mouth_o.set_opacity(1 if m > 0.05 else 0)
        head.mouth_c.set_stroke(opacity=0 if m > 0.05 else 1)
        if m > 0.05:
            head.mouth_o.stretch(0.25 + 0.75 * m, 1)
        if bl > 0.01:
            for e in head.eyes:
                e.stretch(max(0.08, 1 - bl), 1)
        if br:
            head.brows.shift(UP * 0.04 * br)

    def alive(self, scene, seed=1):
        """Моргание раз в 2–5 секунд и движение губ по словам диктора (по таймингу слов текущего бита)."""
        rng = np.random.default_rng(seed)
        state = {"next": rng.uniform(1.5, 3.0), "t": 0.0}

        def upd(m, dt):
            state["t"] += dt
            t = state["t"]
            blink = 0.0
            if t >= state["next"]:
                ph = (t - state["next"]) / 0.16
                blink = np.sin(PI * ph) if ph < 1 else 0
                if ph >= 1:
                    state["next"] = t + rng.uniform(2.0, 5.0)
            mouth = 0.0
            b = getattr(scene, "_cur_beat", None)
            if b is not None and getattr(m, "speaking", True):
                e = scene.renderer.time - b.start
                for w in b.words:
                    if w["t"] - 0.03 <= e < w["t"] + w.get("d", 0.3):
                        mouth = 0.35 + 0.65 * abs(np.sin(2 * PI * 4.5 * (e - w["t"]) + 0.6))
                        break
            pose = dict(mouth=mouth, blink=blink)
            # жесты по таблице scene.cue_table: {бит: [(слово, жест, звук, длительность?)...]}
            if b is not None:
                e = scene.renderer.time - b.start
                for cue in getattr(scene, "cue_table", {}).get(b.id, []):
                    word, kind = cue[0], cue[1]
                    if not kind:
                        continue
                    dur = cue[3] if len(cue) > 3 else 1.2
                    try:
                        t0 = b.cue(word) - 0.15
                    except KeyError:
                        continue
                    if t0 <= e < t0 + dur:
                        base = {k: 0.0 for k in ("la", "ra", "head", "lift", "lean")}
                        base.update(Person.gesture_pose(kind, (e - t0) / dur))
                        pose.update(base)
                        m._cue_active = True
                        break
                else:
                    if getattr(m, "_cue_active", False):
                        pose.update({k: 0.0 for k in ("la", "ra", "head", "lift", "lean")})
                        m._cue_active = False
                    pose.update(getattr(m, "base_pose", {}))
            m._apply(**pose)
        self.add_updater(upd)
        self.speaking = True
        return self

    def hand(self):
        """Центр правой кисти (для инструмента в руке)."""
        return self.submobjects[4][-1].get_center()

    def hold(self, tool, ra=1.35, grip=None):
        """Держать инструмент в правой руке: рука вперёд, инструмент следует за кистью."""
        self.base_pose = dict(ra=ra)
        self._apply(ra=ra)
        g = grip or (lambda: tool.grip.get_center())
        tool.shift(self.hand() - g())
        tool.add_updater(lambda t: t.shift(self.hand() - g()))
        return tool
