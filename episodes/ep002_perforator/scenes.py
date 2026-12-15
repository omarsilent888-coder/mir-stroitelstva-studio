"""Выпуск 2: «Перфоратор или дрель». Ведущий — Серёга. Тексты — в episode.yaml."""
import numpy as np
from manim import *  # noqa: F401,F403

from studio.scene import StudioScene
from studio.style import P, S, FONT, c
from studio.objects import Hero, Drill, Bit, gear, concrete_block, room
from studio.graphics import Plate, Callout, label
from studio import anim as A, fx

FLOOR = -2.6
BLUE = c("#16324F")


def blueprint(scene, w=30, h=18):
    """Фон-«чертёж»: тёмно-синий лист с сеткой."""
    bg = Rectangle(width=w, height=h, fill_color=BLUE, fill_opacity=1, stroke_width=0)
    grid = VGroup(*[Line([x, -h / 2, 0], [x, h / 2, 0]) for x in np.arange(-w / 2, w / 2, 0.5)],
                  *[Line([-w / 2, y, 0], [w / 2, y, 0]) for y in np.arange(-h / 2, h / 2, 0.5)]).set_stroke(c("#2C4F74"), 1.2)
    scene.add(bg, grid)
    return VGroup(bg, grid)


def wplate(text, size=28, color=None):
    return Plate(text, size=size, color=color)


def timer(scene, tracker, pos, color=None):
    t = always_redraw(lambda: Plate(f"{int(tracker.get_value()) // 60}:{int(tracker.get_value()) % 60:02d}", size=34,
                                    color=color or P.INK).move_to(pos))
    scene.add(t)
    return t


def host(scene, x, size=2.9, facing=1, floor=FLOOR):
    h = Hero(size, "seryoga", facing=facing)
    h.shift(np.array([x, floor, 0]) - h.anchor)
    scene.add(h)
    h.alive(scene)
    return h


def heat_glow(bit, k):
    bit.body.set_fill(interpolate_color(c("#B8BEC6"), c("#FF6B1A"), k))


class S01Hook(StudioScene):
    """Дрель минуту мучает бетон, перфоратор — 10 секунд."""

    def construct(self):
        self.add(room(floor_y=FLOOR))
        wall = concrete_block(2.6, 7.0, seed=5, stones=40).move_to([5.6, FLOOR + 3.5, 0])
        self.add(wall)
        self.camera.frame.set(width=12).move_to([1.6, 0.2, 0])
        self.drift(0.01)
        hero = host(self, -1.5)
        drill = Drill("drill").scale(1.25)
        self.add(drill)
        hero.hold(drill)
        drill.update()
        wl = wall.get_left()[0]
        hero.shift(RIGHT * (wl - 0.05 - drill.bit.tip_point()[0]))
        drill.update()
        hy = drill.bit.tip_point()[1]
        with self.beat("fail") as b:
            self.sfx("pop")
            self.play(A.pop_in(drill), run_time=0.4)
            self.at("упираете", lead=0.2)
            spin = drill.bit.spin(5)
            drill.bit.add_updater(spin)
            self.sfx("drill", gain_db=-2, dur=b.until("ямка", minimum=1.0) + 0.3)
            t = ValueTracker(0)
            tm = timer(self, t, self.camera.frame.get_corner(UR) + LEFT * 1.0 + DOWN * 0.6)
            tm.set_z_index(50)
            hole = Rectangle(width=0.01, height=0.13, fill_color=c("#3A3A3A"), fill_opacity=1, stroke_width=0).move_to([wl, hy, 0], aligned_edge=LEFT)
            self.add(hole, drill)
            jitter = lambda m, dt: m.shift(UP * 0.012 * np.sin(self.renderer.time * 70))
            drill.add_updater(jitter)
            dt_ = b.until("ямка", lead=0.3, minimum=1.0)
            self.play(t.animate.set_value(60), hole.animate.stretch_to_fit_width(0.12).move_to([wl, hy, 0], aligned_edge=LEFT),
                      UpdateFromAlphaFunc(drill.bit, lambda m, a: heat_glow(m, a)), run_time=dt_, rate_func=linear)
            drill.remove_updater(jitter)
            drill.bit.remove_updater(spin)
            self.play(self.punch([wl - 0.3, hy, 0], 4.2), run_time=0.35)
            tag = wplate("2 мм за минуту", 22, P.BAD).move_to([wl - 0.9, hy + 0.55, 0])
            self.play(A.pop_in(tag), run_time=0.3)
            self.at("раскалилось", lead=0.1)
            steam = VGroup(*[Line([x, hy + 0.1, 0], [x + 0.05, hy + 0.45, 0], stroke_color=c("#FFFFFF"), stroke_width=4) for x in (wl - 0.7, wl - 0.45, wl - 0.2)])
            self.sfx("buzz", gain_db=-6)
            self.play(LaggedStart(*[Create(s_) for s_ in steam], lag_ratio=0.2), run_time=0.5)
            self.play(FadeOut(steam, shift=UP * 0.2), run_time=b.rest(0.3))
            self.remove(tm)
        with self.beat("win") as b:
            hammer = Drill("hammer").scale(1.25)
            self.at("перфоратор", lead=0.35)
            drill.clear_updaters()
            self.remove(drill)
            self.add(hammer)
            hero.hold(hammer)
            hammer.update()
            hero.shift(RIGHT * (wl - 0.05 - hammer.bit.tip_point()[0]) + UP * 0)
            hammer.update()
            self.sfx("whoosh")
            self.play(FadeOut(tag), self.cam_to([1.6, 0.2, 0], 12, run_time=0.4), A.pop_in(hammer), run_time=0.4)
            self.sfx("vibro", gain_db=0, dur=b.until("готово", minimum=1.0))
            t2 = ValueTracker(0)
            tm2 = timer(self, t2, self.camera.frame.get_corner(UR) + LEFT * 1.0 + DOWN * 0.6, P.OK).set_z_index(50)
            spin = hammer.bit.spin(3)
            hammer.bit.add_updater(spin)
            hy2 = hammer.bit.tip_point()[1]
            hole2 = Rectangle(width=0.01, height=0.16, fill_color=c("#3A3A3A"), fill_opacity=1, stroke_width=0).move_to([wl, hy2, 0], aligned_edge=LEFT)
            self.add(hole2, hammer)
            pen = 1.2
            dur = b.until("готово", minimum=1.0)
            base_x = hero.get_x()

            def drive(m, a):
                m.shift(RIGHT * (base_x + pen * a - m.get_x()) + UP * 0.03 * np.sin(a * dur * 60))
            self.play(UpdateFromAlphaFunc(hero, drive, suspend_mobject_updating=False), t2.animate.set_value(10),
                      hole2.animate.stretch_to_fit_width(pen).move_to([wl, hy2, 0], aligned_edge=LEFT),
                      fx.dust([wl, hy2, 0], P.CONCRETE, n=14, spread=1.0, run_time=dur), fx.shake(self, 0.03, dur, freq=40),
                      run_time=dur, rate_func=linear)
            hammer.bit.remove_updater(spin)
            self.sfx("ding")
            ok = wplate("готово за 10 секунд", 24, P.OK).move_to([wl - 1.6, hy2 + 0.9, 0])
            self.play(A.pop_in(ok), run_time=0.4)
            self.at("секрет", lead=0.2)
            title = VGroup(wplate("Дрель", 44), Text("или", font=FONT, font_size=34, color=P.INK, weight="BOLD"),
                           wplate("Перфоратор?", 44, HAMMER_RED)).arrange(RIGHT, buff=0.35)
            title.move_to(self.camera.frame.get_center() + UP * 2.4).set_z_index(60)
            self.sfx("rise", gain_db=-6)
            self.remove(tm2)
            self.play(FadeOut(ok), LaggedStart(*[A.pop_in(x) for x in title], lag_ratio=0.25), run_time=0.8)
            self.sfx("ding", delay=0.2)
            self.play(Wait(), run_time=b.rest(0.3))


class S02Drill(StudioScene):
    """Дрель в разрезе: мотор и редуктор; шестерни; сверло режет дерево."""

    def construct(self):
        blueprint(self)
        self.camera.frame.set(width=12).move_to(ORIGIN)
        self.drift(0.008)
        hero = host(self, -4.6, 2.6, floor=-3.0)
        self.cue_table = {"inside": [("вращает", "point", None), ("мотор", "point", "pop"), ("редуктор", "point", "pop")],
                          "gears": [("Маленькая", "explain", None), ("растёт", "thumb", "ding")],
                          "cut": [("дерева", "point", None), ("рубанок", "thumb", None)]}
        drill = Drill("drill").scale(2.4).move_to([1.4, 0.2, 0])
        with self.beat("inside") as b:
            self.sfx("whoosh")
            self.play(FadeIn(drill, shift=LEFT * 0.6), run_time=0.5)
            spin = drill.bit.spin(5)
            self.at("вращает", lead=0.1)
            drill.bit.add_updater(spin)
            arrow = Arc(radius=0.45, start_angle=PI / 2, angle=1.6 * PI, stroke_color=P.SUN, stroke_width=6).add_tip(tip_length=0.2)
            arrow.move_to(drill.bit.tip_point() + RIGHT * 0.2)
            self.play(Create(arrow), run_time=0.5)
            self.at("мотор", lead=0.2)
            self.play(drill.animate.cutaway(1), run_time=0.5)
            g1, g2 = drill.gears
            g1.add_updater(lambda m, dt: m.rotate(-dt * 9))
            g2.add_updater(lambda m, dt: m.rotate(dt * 9 * 8 / 14))
            drill.motor.add_updater(lambda m, dt: [l.shift(RIGHT * 0) for l in m[1:]])
            cm = Callout("мотор", drill.motor.get_center(), direction=UP + LEFT, length=0.9, size=26)
            self.play(cm.appear(run_time=0.6))
            self.at("шестерёнки", lead=0.2)
            cg = Callout("редуктор", g2.get_center(), direction=UP + RIGHT, length=0.9, size=26)
            self.play(cg.appear(run_time=0.6), Circumscribe(VGroup(g1, g2), color=P.SUN), run_time=0.8)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("gears") as b:
            big = gear(1.5, 24, c("#9AA3AD")).move_to([2.6, -0.1, 0])
            small = gear(0.62, 10, c("#C0C6CC")).move_to([2.6 - 1.5 - 0.62 + 0.12, 0.0, 0]).rotate(0.15)
            panel = RoundedRectangle(width=8.4, height=5.6, corner_radius=0.25, fill_color=c("#0F2338"), fill_opacity=0.96,
                                     stroke_color=c("#6FA8DC"), stroke_width=3).move_to([1.4, 0.0, 0])
            self.sfx("whoosh")
            self.play(FadeOut(VGroup(cm, cg, arrow)), FadeIn(panel), FadeIn(small), FadeIn(big), run_time=0.5)
            small.add_updater(lambda m, dt: m.rotate(-dt * 6))
            big.add_updater(lambda m, dt: m.rotate(dt * 6 * 10 / 24))
            self.sfx("drill", gain_db=-14, dur=b.duration)
            self.at("Маленькая", lead=0.1)
            t1 = wplate("быстро, но слабо", 24).next_to(small, UP, buff=0.35)
            self.play(A.pop_in(t1), Indicate(small, color=P.SUN, scale_factor=1.1), run_time=0.6)
            self.at("Обороты", lead=0.2)
            t2 = wplate("медленно, но сильно", 24, P.OK).next_to(big, UP, buff=0.2)
            self.play(A.pop_in(t2), Indicate(big, color=P.OK, scale_factor=1.05), run_time=0.6)
            self.at("сила", lead=0.2)
            torque = Arc(radius=1.9, start_angle=-PI / 3, angle=2 * PI / 3, stroke_color=P.OK, stroke_width=9).add_tip(tip_length=0.3).move_arc_center_to(big.get_center())
            self.sfx("pop")
            self.play(Create(torque), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))
            self.remove(panel, big, small, t1, t2, torque)
            small.clear_updaters(); big.clear_updaters()
        with self.beat("cut") as b:
            drill.clear_updaters()
            self.play(drill.animate.cutaway(0).scale(0.7).move_to([-0.6, 0.9, 0]), run_time=0.5)
            drill.bit.add_updater(spin)
            g1.clear_updaters(); g2.clear_updaters()
            wood = VGroup(Rectangle(width=3.0, height=2.0, fill_color=P.WOOD, fill_opacity=1, **dict(stroke_color=P.INK, stroke_width=2.2)),
                          *[Line([-1.5, y, 0], [1.5, y + 0.1 * np.sin(y * 7), 0], stroke_color=P.WOOD_DARK, stroke_width=2) for y in np.linspace(-0.8, 0.8, 7)]
                          ).move_to([3.4, 0.9, 0])
            self.at("дерева", lead=0.3)
            self.play(FadeIn(wood, shift=LEFT * 0.4), run_time=0.4)
            tip_x = wood.get_left()[0]
            self.play(drill.animate.shift(RIGHT * (tip_x - drill.bit.tip_point()[0] + 0.6)), run_time=0.8)
            self.at("кромки", lead=0.2)
            curls = VGroup(*[Arc(radius=0.12 + 0.03 * k, start_angle=0, angle=1.7 * PI, stroke_color=c("#E9C46A"), stroke_width=5)
                             .move_to(drill.bit.tip_point() + LEFT * 0.3) for k in range(5)])
            self.sfx("saw", gain_db=-4, dur=2.0)
            self.play(LaggedStart(*[c_.animate.shift(LEFT * (0.8 + 0.3 * k) + UP * (0.7 + 0.25 * ((k % 3) - 1))).rotate(2)
                                    for k, c_ in enumerate(curls)], lag_ratio=0.15), run_time=1.0)
            self.at("рубанок", lead=0.3)
            plane = VGroup(Polygon([-0.9, 0, 0], [0.9, 0, 0], [0.7, 0.35, 0], [-0.7, 0.35, 0], fill_color=P.WOOD_DARK, fill_opacity=1, **INK2),
                           Circle(radius=0.17, fill_color=HAMMER_RED, fill_opacity=1, **INK2).move_to([-0.4, 0.5, 0])).move_to([-0.6, -1.9, 0])
            board = Rectangle(width=4, height=0.25, fill_color=P.WOOD, fill_opacity=1, **INK2).move_to([-0.6, -2.3, 0])
            shav = Arc(radius=0.2, start_angle=0, angle=1.7 * PI, stroke_color=c("#E9C46A"), stroke_width=6).move_to([-0.1, -1.45, 0])
            self.play(FadeIn(board), A.pop_in(plane), run_time=0.4)
            self.play(plane.animate.shift(RIGHT * 1.0), Create(shav), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.2))


INK2 = dict(stroke_color=P.INK, stroke_width=2.2)
HAMMER_RED = c("#D62828")


class S03Concrete(StudioScene):
    """Бетон — камень со щебнем: сверло трётся и греется; камень надо разбивать."""

    def construct(self):
        blk = concrete_block(8, 6, seed=8, stones=50).move_to([3.4, 0, 0])
        self.add(Rectangle(width=30, height=20, fill_color=c("#F1E9DA"), fill_opacity=1, stroke_width=0), blk)
        self.camera.frame.set(width=11).move_to([0, 0, 0])
        self.drift(0.01)
        hero = host(self, -4.3, 2.6, floor=-3.0)
        self.cue_table = {"stone": [("камень", "point", "pop"), ("щебень", "point", None)],
                          "rub": [("бесполезно", "no", None), ("греется", "shrug", None), ("разбивать", "point", None)]}
        bit = Bit(3.0, 0.42).move_to([-1.0, 0.4, 0])
        with self.beat("stone") as b:
            self.at("камень", lead=0.2)
            lab = wplate("бетон = цемент + песок + щебень", 26).move_to([1.8, 2.55, 0])
            self.play(A.pop_in(lab), run_time=0.4)
            self.at("щебень", lead=0.2)
            stones = [m for m in blk[1:] if isinstance(m, Polygon)][:12]
            self.sfx("click")
            self.play(LaggedStart(*[Indicate(s_, color=P.SUN, scale_factor=1.2) for s_ in stones], lag_ratio=0.08), run_time=1.0)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("rub") as b:
            self.play(FadeOut(lab), FadeIn(bit, shift=RIGHT), run_time=0.4)
            spin = bit.spin(5)
            bit.add_updater(spin)
            self.sfx("drill", gain_db=-6, dur=b.until("Камень", minimum=1.0))
            self.play(bit.animate.shift(RIGHT * (blk.get_left()[0] - bit.tip_point()[0])), run_time=0.4)
            sparks = VGroup(*[Line(ORIGIN, RIGHT * 0.3).rotate(a).move_to(bit.tip_point() + 0.25 * np.array([np.cos(a), np.sin(a), 0]))
                              .set_stroke(c("#FFB703"), 4) for a in np.linspace(PI / 2, 3 * PI / 2, 7)])
            self.at("трётся", lead=0.2)
            self.play(FadeIn(sparks, scale=0.5), run_time=0.3)
            self.play(sparks.animate.scale(1.3).set_opacity(0), UpdateFromAlphaFunc(bit, lambda m, a: heat_glow(m, a)),
                      run_time=b.until("Камень", lead=0.2, minimum=0.6))
            bit.remove_updater(spin)
            self.at("разбивать", lead=0.5)
            target = max([m for m in blk[1:] if isinstance(m, Polygon)], key=lambda m: -abs(m.get_center()[1] - 0.4) - abs(m.get_x() - 0.5))
            hammer = VGroup(Rectangle(width=0.18, height=1.4, fill_color=P.WOOD, fill_opacity=1, **INK2),
                            Rectangle(width=0.8, height=0.36, fill_color=P.METAL, fill_opacity=1, **INK2).shift(UP * 0.75)).rotate(-0.6)
            hammer.move_to(target.get_center() + UP * 1.4 + RIGHT * 0.8)
            self.play(FadeOut(bit), A.pop_in(hammer), run_time=0.3)
            self.play(hammer.animate.rotate(0.9, about_point=hammer.get_bottom()).shift(DOWN * 0.4), run_time=0.15, rate_func=rate_functions.ease_in_quad)
            self.sfx("crack")
            pieces = VGroup(*[target.copy().scale(0.45).shift(v) for v in (LEFT * 0.12, RIGHT * 0.12 + UP * 0.05, DOWN * 0.1)])
            self.remove(target)
            self.play(LaggedStart(*[p.animate.shift(v * 4) for p, v in zip(pieces, (LEFT * 0.12, RIGHT * 0.12 + UP * 0.05, DOWN * 0.1))], lag_ratio=0.1),
                      fx.shake(self, 0.05, 0.3), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))


def sawtooth(width=8.0, teeth=10, h=0.35, y=0.0, color=None, flip=False):
    pts = []
    tw = width / teeth
    for i in range(teeth):
        x = -width / 2 + i * tw
        pts += [[x, 0, 0], [x + tw * 0.8, h, 0], [x + tw, 0, 0]]
    line = VMobject(stroke_color=P.INK, stroke_width=2.5).set_points_as_corners(pts)
    body = Polygon(*pts, [width / 2, -0.6, 0], [-width / 2, -0.6, 0], fill_color=color or P.METAL, fill_opacity=1, **INK2)
    g = VGroup(body)
    if flip:
        g.flip(RIGHT)
    return g.shift(UP * y)


class S04Impact(StudioScene):
    """Ударная дрель: два зубчатых диска (развёртка) — много слабых ударов."""

    def construct(self):
        blueprint(self)
        self.camera.frame.set(width=12).move_to([0.6, 0.2, 0])
        self.drift(0.008)
        hero = host(self, -4.6, 2.6, floor=-3.0)
        self.cue_table = {"ratchet": [("ударную", "point", "pop"), ("зубчиками", "explain", None)],
                          "weak": [("слабый", "shrug", None), ("Кирпичу", "thumb", None), ("бетону", "no", None)]}
        tw = 0.8
        fixed = sawtooth(8.0, 10, 0.35, y=-0.6, color=c("#9AA3AD")).move_to([1.2, -0.95, 0])
        moving = sawtooth(9.6, 12, 0.35, color=c("#C0C6CC"), flip=True)
        base_y = fixed.get_top()[1] + 0.42
        moving.move_to([1.2, base_y, 0])
        chuck_bar = Rectangle(width=0.3, height=0.9, fill_color=c("#22313F"), fill_opacity=1, **INK2).move_to([1.2, base_y + 0.75, 0])
        bit = Bit(1.1, 0.16).rotate(PI / 2).move_to(chuck_bar.get_top() + UP * 0.5)
        with self.beat("ratchet") as b:
            self.at("ударную", lead=0.3)
            tt = wplate("Ударная дрель изнутри", 30).move_to([1.2, 2.95, 0])
            self.sfx("whoosh")
            self.play(A.pop_in(tt), FadeIn(fixed, shift=UP * 0.3), FadeIn(moving, shift=DOWN * 0.3), FadeIn(chuck_bar), FadeIn(bit), run_time=0.6)
            self.at("диска", lead=0.2)
            l1 = wplate("крутится с патроном", 20).next_to(moving, UP, buff=0.15).shift(RIGHT * 2.6)
            l2 = wplate("неподвижный", 20).next_to(fixed, DOWN, buff=0.15).shift(RIGHT * 2.0)
            self.play(FadeIn(l1), FadeIn(l2), run_time=0.4)
            self.at("прижимают", lead=0.2)
            state = {"x": 0.0}

            def ratchet(m, dt):
                state["x"] = (state["x"] + dt * 2.2) % tw
                frac = state["x"] / tw
                lift = 0.35 * (frac / 0.8 if frac < 0.8 else (1 - frac) / 0.2)
                m.move_to([1.2 - state["x"], base_y + lift, 0])
                chuck_bar.move_to([1.2, base_y + 0.75 + lift, 0])
                bit.move_to(chuck_bar.get_top() + UP * 0.5)
            moving.add_updater(ratchet)
            arrows = VGroup(Arrow(ORIGIN, UP * 0.6, buff=0, color=P.SUN, stroke_width=6), Arrow(ORIGIN, DOWN * 0.6, buff=0, color=P.SUN, stroke_width=6)
                            ).arrange(DOWN, buff=0.05).next_to(chuck_bar, LEFT, buff=0.3)
            self.play(FadeIn(arrows), run_time=0.4)
            self.sfx("drill", gain_db=-8, dur=b.rest(0.3) + 3)
            self.play(Wait(), run_time=b.rest(0.3))
        with self.beat("weak") as b:
            self.at("Ударов", lead=0.2)
            cnt = wplate("до 40 000 ударов в минуту", 26, P.ACCENT).move_to([1.2, 2.95, 0])
            self.play(FadeOut(tt), A.pop_in(cnt), run_time=0.4)
            self.at("слабый", lead=0.2)
            tap = VGroup(*[Line(ORIGIN, RIGHT * 0.2).rotate(a).shift(0.18 * np.array([np.cos(a), np.sin(a), 0])) for a in np.linspace(0, TAU, 8, endpoint=False)]
                         ).set_stroke(P.SUN, 3).move_to(bit.get_top() + UP * 0.2)
            weak = wplate("каждый удар слабый", 22).next_to(tap, RIGHT, buff=0.25)
            self.play(FadeIn(tap, scale=0.4), FadeIn(weak), run_time=0.4)
            moving.clear_updaters()
            self.at("Кирпичу", lead=0.3)
            brick = VGroup(*[Rectangle(width=0.9, height=0.4, fill_color=P.BRICK, fill_opacity=1, stroke_color=c("#E8D5C4"), stroke_width=3)
                             .move_to([x + (0.45 if r % 2 else 0), r * 0.4, 0]) for r in range(3) for x in (-0.9, 0, 0.9)]).move_to([-1.0, -1.6, 0])
            conc = concrete_block(2.3, 1.2, seed=2, stones=10).move_to([3.4, -1.6, 0])
            self.play(FadeOut(VGroup(fixed, moving, chuck_bar, bit, arrows, l1, l2, tap, weak)), FadeIn(brick, shift=UP * 0.3), run_time=0.5)
            okm = Text("✓", font=FONT, font_size=60, color=P.OK).next_to(brick, UP, buff=0.2)
            self.sfx("ding")
            self.play(A.pop_in(okm), run_time=0.35)
            self.at("бетону", lead=0.3)
            self.play(FadeIn(conc, shift=UP * 0.3), run_time=0.35)
            meh = wplate("с трудом…", 26, P.BAD).next_to(conc, UP, buff=0.2)
            self.sfx("buzz", gain_db=-4)
            self.play(A.pop_in(meh), run_time=0.35)
            self.play(Wait(), run_time=b.rest(0.2))


class S05Hammer(StudioScene):
    """Электропневматика: кривошип → поршень → воздух → боёк → хвостовик бура."""

    def construct(self):
        blueprint(self)
        self.camera.frame.set(width=12).move_to([1.4, 0.3, 0])
        self.drift(0.006)
        hero = host(self, -5.0, 2.4, floor=-3.0)
        self.cue_table = {"piston": [("иначе", "explain", None), ("поршень", "point", None)],
                          "air": [("пружина", "explain", None), ("боёк", "point", None), ("силы", "surprise", None)],
                          "power": [("меньше", "explain", None), ("сильнее", "thumb", "ding")]}
        y = 0.6
        motor = VGroup(RoundedRectangle(width=1.6, height=1.1, corner_radius=0.1, fill_color=c("#B87333"), fill_opacity=1, **INK2),
                       *[Line([-0.65 + i * 0.13, -0.5, 0], [-0.65 + i * 0.13, 0.5, 0], stroke_color=c("#7A4A1E"), stroke_width=3) for i in range(11)]
                       ).move_to([-2.3, y, 0])
        wheel = VGroup(Circle(radius=0.55, fill_color=c("#C0C6CC"), fill_opacity=1, **INK2), Dot(radius=0.07, color=P.INK)).move_to([-0.8, y, 0])
        pin = Dot(radius=0.09, color=HAMMER_RED)
        cyl_top = Line([0.5, y + 0.33, 0], [4.6, y + 0.33, 0], stroke_color=c("#E9ECEF"), stroke_width=6)
        cyl_bot = Line([0.5, y - 0.33, 0], [4.6, y - 0.33, 0], stroke_color=c("#E9ECEF"), stroke_width=6)
        piston = Rectangle(width=0.35, height=0.6, fill_color=c("#6C757D"), fill_opacity=1, **INK2)
        ram = Rectangle(width=0.75, height=0.56, fill_color=c("#343A40"), fill_opacity=1, **INK2)
        rod = Line(ORIGIN, RIGHT, stroke_color=c("#ADB5BD"), stroke_width=8)
        bit = Bit(2.2, 0.36, carbide=True, sds=True).move_to([4.9 + 1.1, y, 0])
        wall = concrete_block(1.2, 3.4, seed=4, stones=10).move_to([bit.tip_point()[0] + 0.55, y, 0])
        air = VGroup(*[Dot(radius=0.045, color=c("#8ECAE6")) for _ in range(10)])
        th = ValueTracker(0)
        R, ROD = 0.42, 1.55
        shank_x = bit.shank.get_left()[0]
        hits = {"n": 0}

        def geom():
            t = th.get_value()
            pc = wheel.get_center() + R * np.array([np.cos(t), np.sin(t), 0])
            px = wheel.get_x() + R * np.cos(t) + np.sqrt(ROD ** 2 - (R * np.sin(t)) ** 2) + 0.1
            rx = px + 0.95 + 0.75 * max(0.0, np.cos(t - 1.3))
            rx = min(rx, shank_x - 0.37)
            return pc, px, rx
        pin.add_updater(lambda m: m.move_to(geom()[0]))
        piston.add_updater(lambda m: m.move_to([geom()[1], y, 0]))
        ram.add_updater(lambda m: m.move_to([geom()[2], y, 0]))
        rod.add_updater(lambda m: m.put_start_and_end_on(geom()[0], [geom()[1] - 0.17, y, 0]))

        def air_upd(m):
            _, px, rx = geom()
            a, b_ = px + 0.2, rx - 0.4
            for i, d_ in enumerate(m):
                d_.move_to([a + (b_ - a) * (i % 5 + 0.5) / 5, y + (0.12 if i < 5 else -0.12), 0])
        air.add_updater(air_upd)
        with self.beat("piston") as b:
            title = wplate("Перфоратор изнутри", 30).move_to([1.4, 3.0, 0])
            self.sfx("whoosh")
            self.play(A.pop_in(title), FadeIn(motor), FadeIn(wheel), run_time=0.5)
            self.add(rod, pin)
            cm = Callout("мотор", motor.get_center(), direction=DOWN + RIGHT, length=0.9, size=22)
            self.play(cm.appear(run_time=0.5))
            self.at("механизм", lead=0.2)
            self.add(cyl_top, cyl_bot, piston)
            self.play(th.animate.set_value(2 * TAU), FadeOut(cm), run_time=1.0, rate_func=linear)
            self.at("поршень", lead=0.2)
            cp = Callout("поршень", piston.get_center(), direction=DOWN + RIGHT, length=0.9, size=22)
            self.play(th.animate.set_value(5 * TAU), cp.appear(run_time=0.6), run_time=max(0.8, b.rest(0.3)), rate_func=linear)
            self.play(FadeOut(cp), th.animate.increment_value(TAU), run_time=0.4, rate_func=linear)
        with self.beat("air") as b:
            self.add(air, ram, bit, wall)
            self.play(FadeIn(air), FadeIn(ram), FadeIn(bit), FadeIn(wall), th.animate.increment_value(TAU), run_time=0.6, rate_func=linear)
            self.at("воздух", lead=0.2)
            ca = Callout("воздух — как пружина", air.get_center(), direction=UP + RIGHT, length=0.8, size=22)
            self.play(ca.appear(run_time=0.6), th.animate.increment_value(2 * TAU), run_time=1.0, rate_func=linear)
            self.at("боёк", lead=0.2)
            cr = Callout("боёк", ram.get_center(), direction=DOWN + RIGHT, length=0.8, size=22)
            self.play(FadeOut(ca), cr.appear(run_time=0.5), th.animate.increment_value(TAU), run_time=0.6, rate_func=linear)
            self.at("бьёт", lead=0.2)
            # каждый удар: вспышка на хвостовике и звук
            hit_t = b.until("бура", end=True, minimum=1.2) + 0.4
            turns = int(hit_t * 2.2) + 1
            star = VGroup(*[Line(ORIGIN, RIGHT * 0.35).rotate(a).shift(0.2 * np.array([np.cos(a), np.sin(a), 0])) for a in np.linspace(0, TAU, 10, endpoint=False)]
                          ).set_stroke(c("#FFB703"), 5).move_to([shank_x, y, 0])
            for k in range(turns):
                self.sfx("thud", delay=hit_t * (k + 0.55) / turns, gain_db=-4)
            star.add_updater(lambda m: m.set_opacity(1.0 if abs(geom()[2] - (shank_x - 0.37)) < 0.02 else 0))
            self.add(star)
            ck = Callout("хвостовик бура", bit.shank.get_center(), direction=UP + LEFT, length=0.8, size=22)
            self.play(FadeOut(cr), ck.appear(run_time=0.6), th.animate.increment_value(turns * TAU), run_time=hit_t, rate_func=linear)
            self.play(th.animate.increment_value(TAU), FadeOut(ck), run_time=max(0.3, b.rest(0.3)), rate_func=linear)
        with self.beat("power") as b:
            for m in (pin, piston, ram, rod, air, star):
                m.clear_updaters()
            self.at("Ударов", lead=0.2)
            panel = RoundedRectangle(width=9, height=4.2, corner_radius=0.2, fill_color=c("#0F2338"), fill_opacity=0.97,
                                     stroke_color=c("#6FA8DC"), stroke_width=3).move_to([1.4, 0.3, 0]).set_z_index(40)
            cnt = wplate("≈ 4 000–5 000 ударов в минуту", 26).move_to([1.4, 1.8, 0]).set_z_index(41)
            self.sfx("whoosh")
            self.play(FadeIn(panel), A.pop_in(cnt), run_time=0.5)
            self.at("сильнее", lead=0.9)
            names = VGroup(label("ударная дрель", 22, c("#E9ECEF")), label("перфоратор", 22, c("#E9ECEF"))).arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to([-1.3, 0.1, 0])
            b1 = Rectangle(width=0.25, height=0.35, fill_color=c("#2A9D8F"), fill_opacity=1, stroke_width=0).next_to(names[0], RIGHT, buff=0.3).align_to(names[0], DOWN)
            b2 = Rectangle(width=4.2, height=0.35, fill_color=HAMMER_RED, fill_opacity=1, stroke_width=0).next_to(names[1], RIGHT, buff=0.3)
            b1.next_to(names[0], RIGHT, buff=0.3)
            cap = label("сила одного удара", 20, c("#9FB8D0")).next_to(VGroup(b1, b2), DOWN, buff=0.35)
            VGroup(names, b1, b2, cap).set_z_index(41)
            self.play(FadeIn(names), FadeIn(cap), GrowFromEdge(b1, LEFT), run_time=0.4)
            self.sfx("rise", gain_db=-8)
            self.play(GrowFromEdge(b2, LEFT), run_time=0.7)
            self.play(Wait(), run_time=b.rest(0.2))


class S06Bit(StudioScene):
    """Бур крупно: долбит и вращается, напайка колет щебень, канавки выносят пыль."""

    def construct(self):
        blk = concrete_block(9, 6, seed=11, stones=50).move_to([3.0, 0, 0])
        self.add(Rectangle(width=30, height=20, fill_color=c("#F1E9DA"), fill_opacity=1, stroke_width=0), blk)
        self.camera.frame.set(width=10).move_to([0.6, 0.2, 0])
        self.drift(0.01)
        hero = host(self, -3.6, 2.4, floor=-2.8)
        self.cue_table = {"crush": [("вращается", "explain", None), ("раскалывает", "point", None)],
                          "dust": [("канавки", "point", None), ("наружу", "thumb", None)]}
        hole = Rectangle(width=3.2, height=0.62, fill_color=c("#4A4A4A"), fill_opacity=1, stroke_width=0).move_to([blk.get_left()[0] + 1.6, 0.2, 0])
        bit = Bit(6.0, 0.5, carbide=True).move_to([hole.get_right()[0] - 3.0 + 0.05, 0.2, 0])
        stones = [m for m in blk[1:] if isinstance(m, Polygon)]
        tip = bit.tip_point()
        near = sorted(stones, key=lambda m: np.linalg.norm(m.get_center() - tip - RIGHT * 0.3))[:2]
        with self.beat("crush") as b:
            self.add(hole, bit)
            self.sfx("whoosh")
            self.play(FadeIn(hole), FadeIn(bit, shift=RIGHT * 0.5), run_time=0.4)
            spin = bit.spin(2.5)
            bit.add_updater(spin)
            base = bit.get_center().copy()
            bit.add_updater(lambda m, dt: m.move_to(base + RIGHT * 0.06 * max(0, np.sin(self.renderer.time * 2 * PI * 3))))
            n = int(b.duration * 3)
            for k in range(n):
                self.sfx("thud", delay=k / 3.0, gain_db=-10)
            self.at("напайка", lead=0.2)
            cn = Callout("твёрдосплавная напайка", bit.tip.get_center(), direction=UP + RIGHT, length=0.8, size=22)
            self.play(cn.appear(run_time=0.6))
            self.at("раскалывает", lead=0.2)
            self.sfx("crack")
            frags = VGroup()
            for st in near:
                for v in (LEFT * 0.1 + UP * 0.08, RIGHT * 0.1, DOWN * 0.1):
                    frags.add(st.copy().scale(0.4).shift(v))
                self.remove(st)
            self.add(frags)
            self.play(LaggedStart(*[f.animate.shift(np.array([np.random.uniform(-0.5, 0.2), np.random.uniform(-0.4, 0.4), 0])) for f in frags], lag_ratio=0.05),
                      fx.shake(self, 0.03, 0.4), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("dust") as b:
            self.play(FadeOut(cn), FadeOut(frags), run_time=0.3)
            self.at("канавки", lead=0.2)
            path = Line(bit.tip_point() + LEFT * 0.3 + UP * 0.12, hole.get_left() + LEFT * 2.2 + UP * 0.25)
            flow = fx.Flow if hasattr(fx, "Flow") else None
            from studio.graphics import Flow
            dust = Flow(path, color=c("#CFCBC2"), n=24, radius=0.06, speed=0.5)
            dust2 = Flow(Line(bit.tip_point() + LEFT * 0.3 + DOWN * 0.12, hole.get_left() + LEFT * 2.2 + DOWN * 0.1), color=c("#BDB7AA"), n=20, radius=0.05, speed=0.45)
            self.add(dust, dust2)
            cs = Callout("канавки-шнек", bit.flutes[len(bit.flutes) // 2].get_center(), direction=UP + RIGHT, length=0.9, size=22)
            self.play(cs.appear(run_time=0.6))
            self.at("наружу", lead=0.2)
            self.play(fx.dust(hole.get_left() + LEFT * 0.3, c("#CFCBC2"), n=16, spread=1.4, run_time=1.0), run_time=1.0)
            self.play(Wait(), run_time=b.rest(0.2))


class S07Chuck(StudioScene):
    """Патрон SDS: бур ходит вперёд-назад, удар идёт в стену, а не в руки."""

    def construct(self):
        blueprint(self)
        self.camera.frame.set(width=12).move_to([0.6, 0.3, 0])
        self.drift(0.008)
        hero = host(self, -4.6, 2.5, floor=-3.0)
        self.cue_table = {"sds": [("патрон", "point", "pop"), ("намертво", "no", None), ("сантиметр", "explain", None)],
                          "why": [("руки", "shrug", None), ("стене", "thumb", "ding")]}
        y = 0.6
        sleeve = VGroup(Rectangle(width=3.2, height=0.32, fill_color=c("#22313F"), fill_opacity=1, **INK2).move_to([0.6, y + 0.5, 0]),
                        Rectangle(width=3.2, height=0.32, fill_color=c("#22313F"), fill_opacity=1, **INK2).move_to([0.6, y - 0.5, 0]))
        bit = Bit(5.2, 0.62, carbide=True, sds=True).move_to([0.6 - 1.4 + 2.6, y, 0])
        balls = VGroup(*[Circle(radius=0.12, fill_color=c("#ADB5BD"), fill_opacity=1, **INK2) for _ in range(2)])
        groove_x = bit.shank.get_center()[0]
        balls[0].move_to([groove_x, y + 0.3, 0]); balls[1].move_to([groove_x, y - 0.3, 0])
        ram = Rectangle(width=0.8, height=0.6, fill_color=c("#343A40"), fill_opacity=1, **INK2).move_to([bit.shank.get_left()[0] - 0.5, y, 0])
        with self.beat("sds") as b:
            self.at("патрон", lead=0.2)
            title = wplate("Патрон SDS", 30).move_to([0.6, 3.0, 0])
            self.sfx("whoosh")
            self.play(A.pop_in(title), FadeIn(sleeve), FadeIn(bit), FadeIn(balls), FadeIn(ram), run_time=0.6)
            self.at("намертво", lead=0.3)
            cb = Callout("шарики держат бур в пазах", balls[0].get_center(), direction=UP + LEFT, length=0.7, size=20)
            self.play(cb.appear(run_time=0.6))
            self.at("ходить", lead=0.2)
            x0 = bit.get_x()
            amp = 0.45
            tr = ValueTracker(0)
            bit.add_updater(lambda m: m.set_x(x0 + amp * max(0, np.sin(tr.get_value()))))
            balls.add_updater(lambda m: m.set_x(groove_x + amp * max(0, np.sin(tr.get_value()))))
            ram.add_updater(lambda m: m.set_x(bit.shank.get_left()[0] - 0.42 - 0.35 * max(0, np.cos(tr.get_value()))))
            dim = DoubleArrow([x0 + 2.6, y - 0.75, 0], [x0 + 2.6 + amp * 2.2, y - 0.75, 0], buff=0, color=P.SUN, stroke_width=5)
            dl = wplate("≈ 1 см", 22).next_to(dim, DOWN, buff=0.1)
            self.play(FadeOut(cb), FadeIn(dim), FadeIn(dl), tr.animate.set_value(8 * PI), run_time=max(1.2, b.rest(0.3)), rate_func=linear)
        with self.beat("why") as b:
            self.at("корпус", lead=0.2)
            weak = VGroup(*[Arrow([x, y + 1.0, 0], [x, y + 1.6, 0], buff=0, color=c("#9FB8D0"), stroke_width=3) for x in (0.0, 1.0)])
            tag = wplate("в корпус и руки — мало", 20).move_to([0.5, y + 2.0, 0])
            self.play(tr.animate.increment_value(4 * PI), FadeIn(weak), FadeIn(tag), FadeOut(title), run_time=1.0, rate_func=linear)
            self.at("стене", lead=0.4)
            big = Arrow(bit.tip_point(), bit.tip_point() + RIGHT * 1.6, buff=0, color=HAMMER_RED, stroke_width=12)
            t2 = wplate("в стену — всё!", 24, HAMMER_RED).next_to(big, UP, buff=0.15)
            self.sfx("thud")
            self.play(GrowArrow(big), A.pop_in(t2), tr.animate.increment_value(2 * PI), run_time=0.6, rate_func=linear)
            self.play(tr.animate.increment_value(4 * PI), run_time=max(0.3, b.rest(0.2)), rate_func=linear)
            for m in (bit, balls, ram):
                m.clear_updaters()


def mode_icon(kind):
    rot = Arc(radius=0.35, start_angle=PI / 2, angle=1.5 * PI, stroke_color=P.INK, stroke_width=5).add_tip(tip_length=0.15)
    ham = VGroup(Rectangle(width=0.1, height=0.55, fill_color=P.INK, fill_opacity=1, stroke_width=0),
                 Rectangle(width=0.42, height=0.18, fill_color=P.INK, fill_opacity=1, stroke_width=0).shift(UP * 0.3))
    if kind == "drill":
        g = VGroup(rot)
    elif kind == "both":
        g = VGroup(rot.scale(0.85), ham.scale(0.7))
    else:
        g = VGroup(ham)
    disc = Circle(radius=0.6, fill_color=P.PAPER, fill_opacity=1, **INK2)
    return VGroup(disc, g.move_to(disc))


class S08Modes(StudioScene):
    """Три режима: переключатель + долбление плитки."""

    def construct(self):
        self.add(room(floor_y=FLOOR))
        self.camera.frame.set(width=12).move_to([1.0, 0.3, 0])
        self.drift(0.008)
        hero = host(self, -3.8, 2.6)
        self.cue_table = {"modes": [("три", "explain", None)], "chisel": [("долбление", "point", None)]}
        tool = Drill("hammer").scale(1.7).move_to([1.6, -1.0, 0])
        dial = VGroup(Circle(radius=0.55, fill_color=c("#22313F"), fill_opacity=1, **INK2),
                      Line(ORIGIN, UP * 0.42, stroke_color=P.SUN, stroke_width=8)).move_to([1.4, 0.15, 0])
        icons = VGroup(mode_icon("drill"), mode_icon("both"), mode_icon("hammer")).arrange(RIGHT, buff=1.5).move_to([1.6, 2.0, 0])
        names = VGroup(*[label(t, 20) for t in ("сверление", "с ударом", "долбление")])
        for n_, ic in zip(names, icons):
            n_.next_to(ic, UP, buff=0.12)
        angles = {0: 0.9, 1: 0.0, 2: -0.9}
        with self.beat("modes") as b:
            self.sfx("whoosh")
            self.play(FadeIn(tool, shift=LEFT * 0.3), FadeIn(dial), run_time=0.5)
            self.at("три", lead=0.2)
            self.play(LaggedStart(*[A.pop_in(i) for i in icons], lag_ratio=0.2), run_time=0.6)
            for k, w in enumerate(("Сверление", "ударом")):
                self.at(w, lead=0.25)
                self.sfx("click")
                self.play(Rotate(dial[1], angles[k] - (angles[k - 1] if k else 0), about_point=dial[0].get_center()),
                          icons[k][0].animate.set_fill(P.SUN), FadeIn(names[k]), run_time=0.4)
                sub = wplate("дерево, металл" if k == 0 else "бетон, кирпич", 18).next_to(icons[k], DOWN, buff=0.15)
                self.play(FadeIn(sub, shift=UP * 0.1), run_time=0.3)
                self.add(sub)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("chisel") as b:
            self.at("долбление", lead=0.25)
            self.sfx("click")
            self.play(Rotate(dial[1], angles[2] - angles[1], about_point=dial[0].get_center()), icons[2][0].animate.set_fill(P.SUN),
                      FadeIn(names[2]), run_time=0.4)
            self.at("зубило", lead=0.3)
            tiles = VGroup(*[Square(0.7, fill_color=c("#8ECAE6"), fill_opacity=1, stroke_color=c("#FFFFFF"), stroke_width=3).move_to([5.0, y_, 0])
                             for y_ in np.arange(-2.2, 0.0, 0.72)])
            self.play(FadeIn(tiles), tool.animate.shift(LEFT * 0.2), run_time=0.4)
            self.at("сбиваем", lead=0.2)
            n = len(tiles)
            for k in range(n):
                self.sfx("crack", delay=0.18 * k, gain_db=-6)
            self.play(LaggedStart(*[t.animate.shift(DOWN * 3 + LEFT * 0.6).rotate(0.8) for t in tiles], lag_ratio=0.15),
                      fx.shake(self, 0.03, 0.18 * n), run_time=0.18 * n + 0.3)
            self.play(Wait(), run_time=b.rest(0.2))


class S09Tips(StudioScene):
    """Советы: не давить, вынимать бур, очки."""

    def construct(self):
        self.add(room(floor_y=FLOOR))
        wall = concrete_block(2.6, 7.0, seed=6, stones=36).move_to([5.6, FLOOR + 3.5, 0])
        self.add(wall)
        self.camera.frame.set(width=11).move_to([1.8, 0.4, 0])
        self.drift(0.008)
        hero = host(self, -1.0)
        tool = Drill("hammer").scale(1.25)
        self.add(tool)
        hero.hold(tool)
        tool.update()
        wl = wall.get_left()[0]
        hero.shift(RIGHT * (wl + 0.2 - tool.bit.tip_point()[0]))
        tool.update()
        with self.beat("press") as b:
            tag = wplate("Совет от Серёги", 30, P.ACCENT).move_to([1.8, 2.8, 0])
            self.sfx("pop")
            self.play(A.pop_in(tag), run_time=0.4)
            self.at("наваливайтесь", lead=0.2)
            hero.base_pose = dict(ra=1.35, lean=-0.25)
            push = Arrow(hero.get_center() + LEFT * 1.8 + UP * 0.6, hero.get_center() + LEFT * 0.6 + UP * 0.6, buff=0, color=P.BAD, stroke_width=9)
            self.sfx("buzz", gain_db=-4)
            self.play(GrowArrow(push), run_time=0.5)
            cross = Cross(push, stroke_color=P.BAD, stroke_width=8, scale_factor=1.2)
            self.play(Create(cross), run_time=0.3)
            self.at("сам", lead=0.2)
            hero.base_pose = dict(ra=1.35)
            okp = wplate("лёгкий нажим", 24, P.OK).move_to(push)
            self.play(FadeOut(push), FadeOut(cross), A.pop_in(okp), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("safety") as b:
            self.at("вынимайте", lead=0.2)
            self.sfx("whoosh")
            self.play(FadeOut(okp), hero.animate.shift(LEFT * 0.8), run_time=0.4)
            self.play(fx.dust([wl, tool.bit.tip_point()[1], 0], c("#CFCBC2"), n=14, spread=1.0), run_time=0.8)
            self.at("очки", lead=0.4)
            head = hero.submobjects[5]
            eyes = head[4]
            gog = VGroup(RoundedRectangle(width=eyes.width * 1.5, height=eyes.height * 1.5, corner_radius=0.08, fill_color=c("#8ECAE6"), fill_opacity=0.45,
                                          stroke_color=P.INK, stroke_width=4),
                         Line(LEFT * eyes.width, LEFT * eyes.width * 1.9, stroke_color=P.INK, stroke_width=5)).move_to(eyes.get_center())
            gog.add_updater(lambda m: m.move_to(hero.submobjects[5][4].get_center() + LEFT * 0.02))
            self.sfx("ding")
            self.play(self.punch(hero.submobjects[5].get_center(), 4.5), FadeIn(gog, shift=DOWN * 0.4), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))


class S10Outro(StudioScene):
    def construct(self):
        blueprint(self)
        self.camera.frame.set(width=12).move_to(ORIGIN)
        self.drift(0.006)
        hero = host(self, 0.0, 2.6, floor=-3.0)
        self.cue_table = {"sum": [("секрет", "explain", None), ("режет", "point", None), ("бьёт", "point", None), ("Подписывайтесь", "wave", "ding", 1.6)]}
        d1 = Drill("drill").scale(1.3).move_to([-3.0, 1.2, 0])
        d2 = Drill("hammer").scale(1.3).move_to([3.0, 1.2, 0])
        with self.beat("sum") as b:
            self.at("дрель", lead=0.2)
            t1 = wplate("Дрель режет", 32, c("#2A9D8F")).next_to(d1, UP, buff=0.3)
            self.sfx("pop")
            self.play(FadeIn(d1, shift=RIGHT * 0.3), A.pop_in(t1), run_time=0.5)
            self.at("перфоратор", lead=0.2)
            t2 = wplate("Перфоратор бьёт", 32, HAMMER_RED).next_to(d2, UP, buff=0.3)
            self.sfx("thud")
            self.play(FadeIn(d2, shift=LEFT * 0.3), A.pop_in(t2), fx.shake(self, 0.04, 0.3), run_time=0.5)
            self.at("Подписывайтесь", lead=0.3)
            sub = wplate("Мир строительства — подписывайтесь!", 30).move_to([0, -0.5, 0])
            self.play(A.pop_in(sub), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.3))
