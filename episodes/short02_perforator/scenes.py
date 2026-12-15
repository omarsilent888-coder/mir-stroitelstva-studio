"""Shorts 2: «Почему дрель не берёт бетон» (вертикальный кадр)."""
import numpy as np
from manim import *  # noqa: F401,F403

from studio.scene import StudioScene
from studio.style import P, c
from studio.objects import Drill, concrete_block, room
from studio.graphics import Plate
from studio.reuse import episode_module
from studio.shorts import header
from studio import anim as A, fx

E2 = episode_module("ep002_perforator")
FLOOR = -2.6


class Short02(StudioScene):
    def construct(self):
        self.add(room(floor_y=FLOOR))
        wall = concrete_block(3.0, 12.0, seed=5, stones=70).move_to([3.4, FLOOR + 5.0, 0])
        self.add(wall)
        self.camera.frame.set(width=6.6).move_to([0.1, 1.4, 0])
        self.drift(0.004)
        hero = E2.host(self, -1.6, 2.2)
        hero.set_z_index(20)
        self.cue_table = {"hook": [("Почему", "shrug", None)], "why": [("щебень", "point", None)],
                          "hammer": [("иначе", "explain", None)], "result": [("десять", "thumb", "ding")],
                          "tip": [("дави", "no", None), ("Подписывайся", "wave", "ding", 1.6)]}
        wl = wall.get_left()[0]
        hd = header(self, "ДРЕЛЬ vs БЕТОН", E2.HAMMER_RED)

        def mount(kind):
            t = Drill(kind).scale(0.95).set_z_index(25)
            self.add(t)
            hero.hold(t)
            t.update()
            hero.shift(RIGHT * (wl - 0.05 - t.bit.tip_point()[0]))
            t.update()
            return t

        drill = mount("drill")
        hy = drill.bit.tip_point()[1]
        t = ValueTracker(0)
        with self.beat("hook") as b:
            self.sfx("whoosh")
            self.play(A.pop_in(hd), run_time=0.5)
            spin = drill.bit.spin(5)
            drill.bit.add_updater(spin)
            tm = E2.timer(self, t, [0.2, 3.2, 0])
            tm.set_z_index(60)
            hole = Rectangle(width=0.01, height=0.13, fill_color=c("#3A3A3A"), fill_opacity=1, stroke_width=0).move_to([wl, hy, 0], aligned_edge=LEFT)
            self.add(hole)
            dt_ = b.until("миллиметра", lead=0.1, minimum=1.5)
            self.sfx("drill", gain_db=-2, dur=dt_)
            self.play(t.animate.set_value(60), hole.animate.stretch_to_fit_width(0.1).move_to([wl, hy, 0], aligned_edge=LEFT),
                      UpdateFromAlphaFunc(drill.bit, lambda m, a: E2.heat_glow(m, a)), run_time=dt_, rate_func=linear)
            drill.bit.remove_updater(spin)
            mm = Plate("2 мм", size=40, color=P.BAD).move_to([wl - 0.9, hy + 1.0, 0]).set_z_index(60)
            self.sfx("buzz", gain_db=-6)
            self.play(A.pop_in(mm), self.punch([wl - 0.4, hy + 0.4, 0], 4.2), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("why") as b:
            self.play(FadeOut(mm), FadeOut(tm), self.cam_to([0.1, 1.0, 0], 6.6, run_time=0.5), run_time=0.5)
            self.at("режет", lead=0.2)
            # врезка-лупа: сверло скользит по камню
            lens = Circle(radius=1.4, fill_color=c("#F1F3F5"), fill_opacity=1, stroke_color=P.INK, stroke_width=6).move_to([0.6, 3.0, 0]).set_z_index(50)
            stone = Polygon([-0.9, -0.2, 0], [-0.2, 0.5, 0], [0.8, 0.3, 0], [0.9, -0.5, 0], [-0.4, -0.8, 0],
                            fill_color=c("#6C757D"), fill_opacity=1, stroke_color=P.INK, stroke_width=3).scale(0.9).move_to(lens.get_center() + RIGHT * 0.4).set_z_index(51)
            tip = Polygon([-1.2, 0.15, 0], [-0.3, 0.15, 0], [-0.1, 0, 0], [-0.3, -0.15, 0], [-1.2, -0.15, 0],
                          fill_color=c("#ADB5BD"), fill_opacity=1, stroke_color=P.INK, stroke_width=3).move_to(lens.get_center() + LEFT * 0.6).set_z_index(52)
            self.sfx("pop")
            self.play(GrowFromCenter(lens), FadeIn(stone), FadeIn(tip), run_time=0.5)
            self.sfx("saw", gain_db=-8, dur=1.2)
            self.play(Rotate(tip, 0.25, rate_func=there_and_back, run_time=0.6), run_time=0.6)
            self.play(Rotate(tip, -0.25, rate_func=there_and_back, run_time=0.6), run_time=0.6)
            self.at("твёрже", lead=0.2)
            hard = Plate("щебень твёрже стали", size=26, color=P.BAD).next_to(lens, DOWN, buff=0.15).set_z_index(60)
            self.play(A.pop_in(hard), Indicate(stone, color=P.BAD), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("hammer") as b:
            self.at("Перфоратор", lead=0.3)
            drill.clear_updaters()
            self.remove(drill)
            hammer = mount("hammer")
            self.sfx("whoosh")
            self.play(A.pop_in(hammer), FadeOut(hard), FadeOut(tip), run_time=0.4)
            ram = Polygon([-1.2, 0.15, 0], [-0.3, 0.15, 0], [-0.1, 0, 0], [-0.3, -0.15, 0], [-1.2, -0.15, 0],
                          fill_color=E2.HAMMER_RED, fill_opacity=1, stroke_color=P.INK, stroke_width=3).move_to(lens.get_center() + LEFT * 0.6).set_z_index(52)
            self.add(ram)
            self.at("бьёт", lead=0.2)
            hits = 6
            for k in range(hits):
                self.sfx("thud", gain_db=-6)
                self.play(ram.animate.shift(RIGHT * 0.25), run_time=0.09, rate_func=rush_into)
                self.play(ram.animate.shift(LEFT * 0.25), run_time=0.09)
            self.at("дробит", lead=0.2)
            shards = VGroup(*[Polygon(*[np.array([np.cos(a), np.sin(a), 0]) * r for a, r in zip(np.linspace(0, TAU, 5, endpoint=False), np.random.default_rng(k).uniform(0.1, 0.22, 5))],
                                      fill_color=c("#6C757D"), fill_opacity=1, stroke_color=P.INK, stroke_width=2).move_to(stone.get_center() + np.array([(k % 3 - 1) * 0.35, (k // 3 - 0.5) * 0.4, 0]))
                              for k in range(6)]).set_z_index(51)
            self.sfx("crack")
            self.play(FadeOut(stone), FadeIn(shards), run_time=0.3)
            self.play(LaggedStart(*[s.animate.shift(np.array([np.cos(i), np.sin(i), 0]) * 0.4).rotate(0.6) for i, s in enumerate(shards)], lag_ratio=0.05), run_time=0.6)
            self.at("крошку", lead=0.2)
            self.play(FadeOut(shards, shift=LEFT * 0.6), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("result") as b:
            self.play(FadeOut(lens), FadeOut(ram), run_time=0.3)
            t.set_value(0)
            tm2 = E2.timer(self, t, [0.2, 3.2, 0], color=P.OK)
            tm2.set_z_index(60)
            spin = hammer.bit.spin(3)
            hammer.bit.add_updater(spin)
            hole2 = Rectangle(width=0.01, height=0.15, fill_color=c("#3A3A3A"), fill_opacity=1, stroke_width=0).move_to([wl, hy, 0], aligned_edge=LEFT)
            self.add(hole2)
            dur = b.until("секунд", end=True, minimum=1.4)
            self.sfx("drill", gain_db=-2, dur=dur)
            for k in range(int(dur * 4)):
                self.sfx("thud", delay=k * 0.25, gain_db=-10)
            self.play(t.animate.set_value(10), hole2.animate.stretch_to_fit_width(1.6).move_to([wl, hy, 0], aligned_edge=LEFT),
                      hero.animate.shift(RIGHT * 0.0), run_time=dur, rate_func=linear)
            hammer.bit.remove_updater(spin)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("tip") as b:
            self.at("дави", lead=0.2)
            tip_p = Plate("лёгкий нажим", size=30, color=P.OK).move_to([0.0, 2.2, 0]).set_z_index(60)
            self.play(A.pop_in(tip_p), run_time=0.4)
            self.at("Подписывайся", lead=0.2)
            sub = Plate("Мир строительства\nподписывайся!", size=32).move_to([0.4, -0.4 + 4.0, 0]).set_z_index(60)
            self.play(FadeOut(tip_p), FadeOut(tm2), A.pop_in(sub), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.4))
