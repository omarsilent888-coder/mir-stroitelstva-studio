"""Проба героя канала: Серёга знакомится со зрителем и показывает слои грунта."""
import importlib.util
from pathlib import Path

from manim import *  # noqa: F401,F403
from studio.scene import StudioScene
from studio.style import P, S, FONT, c
from studio.objects import Hero, soil_pile
from studio.graphics import Plate
from studio import anim as A, fx

_spec = importlib.util.spec_from_file_location("ep001_scenes", Path(__file__).parent.parent / "ep001_dom" / "scenes.py")
E1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E1)
SURFACE = E1.SURFACE


class H01Intro(StudioScene):
    def construct(self):
        d = E1.site(0)
        E1.add_site(self, d)
        E1.live_backdrop(self, d)
        self.camera.frame.set(width=9).move_to([-1, 0.2, 0])
        self.drift(0.008)
        hero = Hero(1.9, "seryoga").move_to([-8, SURFACE, 0], aligned_edge=DOWN)
        hero.shift(np.array([-8, SURFACE, 0]) - hero.anchor)
        self.add(hero)
        hero.alive(self)
        house = d["house"]
        with self.beat("hello") as b:
            self.play(hero.walk_to(-2.0, run_time=b.until("Привет", end=True, minimum=0.8) + 0.2), run_time=b.until("Привет", end=True, minimum=0.8) + 0.2)
            self.sfx("pop")
            self.play(hero.gesture("wave", 1.1), self.punch(hero.get_center() + UP * 0.4, 6.0), run_time=1.1)
            self.at("строю", lead=0.2)
            ghost = DashedVMobject(Polygon([-1.0, SURFACE, 0], [3.0, SURFACE, 0], [3.0, SURFACE + 1.8, 0], [1.0, SURFACE + 3.0, 0],
                                           [-1.0, SURFACE + 1.8, 0], stroke_color=P.PAPER, stroke_width=4), num_dashes=40).shift(RIGHT * 0.8)
            self.sfx("whoosh")
            self.play(self.cam_to([0.4, 0.4, 0], 9.5, run_time=0.5), Create(ghost), hero.gesture("point", 1.4), run_time=1.0)
            self.at("начинается", lead=0.2)
            self.play(FadeOut(ghost), hero.gesture("think", 1.2), run_time=1.2)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("look") as b:
            self.at("траву", lead=0.2)
            ring = Ellipse(width=2.4, height=0.5, stroke_color=P.ACCENT, stroke_width=5).move_to([0.6, SURFACE, 0])
            self.sfx("pop")
            self.play(Create(ring), hero.gesture("point", 1.2), self.punch([0.2, SURFACE + 0.4, 0], 6.0), run_time=0.8)
            self.at("пирог", lead=0.3)
            cake = VGroup(*[Rectangle(width=1.0, height=0.22, fill_color=col, fill_opacity=1, stroke_color=P.INK, stroke_width=2)
                            .shift(DOWN * 0.22 * i) for i, col in enumerate((P.GRASS, P.TOPSOIL, P.CLAY, P.SAND))])
            cake.move_to(hero.get_top() + UP * 0.5 + RIGHT * 0.6)
            self.sfx("pop")
            self.play(A.pop_in(cake), hero.gesture("surprise", 0.9), run_time=0.6)
            self.at("заглянем", lead=0.2)
            knife = Line([-6, SURFACE, 0], [6, SURFACE, 0], stroke_color=P.PAPER, stroke_width=6)
            self.sfx("swoosh_down")
            self.play(FadeOut(cake), FadeOut(ring), knife.animate.shift(DOWN * 4), self.cam_to([0, -1.8, 0], 11, run_time=0.9),
                      hero.gesture("cheer", 0.9), run_time=0.9)
            self.remove(knife)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("layers") as b:
            g = d["ground"]
            for name, w in (("Почва", "почва"), ("Суглинок", "суглинок"), ("Глина", "глина"), ("Песок", "песок")):
                lay = g.layers[name][0]
                y = SURFACE - 0.2 if name == "Почва" else (lay.get_top()[1] - 0.5 if name == "Песок" else lay.get_center()[1])
                tag = Plate(name, size=26).move_to([3.0, y, 0])
                self.at(w, lead=0.15)
                self.sfx("pop")
                self.play(FadeIn(tag, shift=LEFT * 0.3), Indicate(lay, color=P.PAPER, scale_factor=1.0),
                          hero.gesture("point", 0.5), run_time=0.45)
                if name == "Почва":
                    rts = E1.roots(-2.5, 2.5, SURFACE - 0.02, 0.32, n=12)
                    self.play(Create(rts), run_time=0.4)
            self.at("дом", lead=0.6)
            hs = VGroup(house.foundation, house.walls, house.slab, house.gable, house.roof_frame, house.roof_cover, house.windows, house.door)
            hs.shift(RIGHT * 1.2)
            self.play(self.cam_to([0.6, 0.2, 0], 12, run_time=0.5), run_time=0.5)
            self.add(hs, hero)
            self.play(A.drop_in(hs, 2.0, run_time=0.5), run_time=0.5)
            self.sfx("thud")
            self.play(fx.shake(self, 0.06, 0.35), hero.gesture("cheer", 1.0), run_time=1.0)
            self.sfx("ding")
            self.play(Wait(), run_time=b.rest(0.3))
