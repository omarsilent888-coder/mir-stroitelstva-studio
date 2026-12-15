"""Shorts 3: «Опасна ли трещина? Простой тест маяком» (вертикальный кадр)."""
import numpy as np
from manim import *  # noqa: F401,F403

from studio.scene import StudioScene
from studio.style import P, c
from studio.objects import room
from studio.graphics import Plate
from studio.reuse import episode_module
from studio.shorts import header
from studio import anim as A, fx

E3 = episode_module("ep003_treshchiny")
FLOOR = -2.6


class Short03(StudioScene):
    def construct(self):
        self.add(room(floor_y=FLOOR, wall=c("#E9DFCF")))
        self.camera.frame.set(width=6.4).move_to([0.3, 1.6, 0])
        self.drift(0.004)
        cr = E3.crack_path([1.0, 6.4, 0], [1.5, -1.4, 0], seed=6, jag=0.15, n=16)
        hero = E3.host(self, -1.3, 2.5)
        hero.set_z_index(20)
        self.cue_table = {"hook": [("Опасно", "shrug", None), ("тест", "point", None)],
                          "beacon": [("маяк", "point", "pop")], "wait": [("месяцев", "think", None)],
                          "ok": [("цел", "thumb", "ding")], "bad": [("лопнул", "surprise", None), ("специалиста", "point", None)],
                          "outro": [("Подписывайся", "wave", "ding", 1.6)]}
        hd = header(self, "ОПАСНА ЛИ ТРЕЩИНА?", P.BAD)
        mid = cr.point_from_proportion(0.42)
        with self.beat("hook") as b:
            self.sfx("crack")
            self.play(Create(cr), fx.shake(self, 0.04, 0.3), run_time=0.7)
            self.play(A.pop_in(hd), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("beacon") as b:
            self.at("гипса", lead=0.3)
            beacon = E3.gypsum_beacon(mid, PI / 2)
            beacon.set_z_index(10)
            self.sfx("block", gain_db=-4)
            self.play(self.cam_to(mid + DOWN * 0.6, 5.0, run_time=0.5), GrowFromCenter(beacon), run_time=0.5)
            self.at("дату", lead=0.2)
            self.play(Indicate(beacon[1], color=P.ACCENT, scale_factor=1.4), run_time=0.6)
            self.at("маяк", lead=0.2)
            lab = Plate("маяк", size=36, color=P.ACCENT).next_to(beacon, LEFT, buff=0.3).set_z_index(60)
            self.play(A.pop_in(lab), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("wait") as b:
            months = ValueTracker(0)
            cal = always_redraw(lambda: Plate(f"прошло месяцев: {int(months.get_value())}", size=24).move_to(mid + UP * 1.5).set_z_index(60))
            self.play(FadeOut(lab), run_time=0.2)
            self.add(cal)
            self.sfx("tick", gain_db=-4)
            self.play(months.animate.set_value(2), run_time=max(0.8, b.rest(0.3)), rate_func=linear)
            self.play(Wait(), run_time=b.rest(0.2))
        state = self.camera.frame.copy()
        with self.beat("ok") as b:
            okp = Plate("ЦЕЛ ✓\nможно заделать", size=26, color=P.OK).move_to(mid + DOWN * 1.3).set_z_index(60)
            self.play(A.pop_in(okp), Circumscribe(beacon, color=P.OK), run_time=0.7)
            self.at("заделать", lead=0.3)
            fill = cr.copy().set_stroke(c("#F3E3C3"), 12)
            self.play(Create(fill), run_time=0.8)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("bad") as b:
            self.remove(fill)
            self.play(FadeOut(okp), run_time=0.2)
            self.at("лопнул", lead=0.3)
            g = E3.crack_path(beacon.get_left(), beacon.get_right(), seed=3, jag=0.06, n=5).set_stroke(P.BAD, 6).set_z_index(11)
            self.sfx("crack")
            self.play(Create(g), fx.shake(self, 0.05, 0.35), run_time=0.4)
            badp = Plate("ЛОПНУЛ ✗\nзовите специалиста", size=26, color=P.BAD).move_to(mid + DOWN * 1.3).set_z_index(60)
            self.play(A.pop_in(badp), run_time=0.4)
            self.at("замазывайте", lead=0.2)
            no = VGroup(Line(UL, DR), Line(UR, DL)).set_stroke(P.BAD, 10).scale(0.4).move_to(mid + RIGHT * 1.3).set_z_index(60)
            self.sfx("buzz", gain_db=-6)
            self.play(Create(no), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("outro") as b:
            self.play(FadeOut(no), FadeOut(badp), FadeOut(cal), self.cam_to([0.3, 1.6, 0], 6.4, run_time=0.5), run_time=0.5)
            self.at("Подписывайся", lead=0.2)
            sub = Plate("Мир строительства\nподписывайся!", size=32).move_to([0.3, 2.6, 0]).set_z_index(60)
            self.play(A.pop_in(sub), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.4))
