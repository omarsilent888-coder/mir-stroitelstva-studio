"""Выпуск 1: «Как построить дом на пустом участке». Тестовый фрагмент — первые три сцены."""
from manim import *  # noqa: F401,F403

from studio.scene import StudioScene
from studio.style import P, S
from studio.objects import sky, sun, cloud, tree, Ground, House, HouseSpec, Excavator
from studio.graphics import Plate, Callout, Dimension, label
from studio import anim as A

SURFACE = -1.2
SOIL = [
    ("Почва", P.TOPSOIL, 0.4),
    ("Суглинок", P.LOAM, 0.9),
    ("Глина", P.CLAY, 1.0),
    ("Песок", P.SAND, 2.6),
]
SPEC = HouseSpec()
PIT_W = SPEC.width + 0.9
PIT_DEPTH = SPEC.found_depth + SPEC.cushion_h


def make_plot():
    """Общая «декорация» участка — одинаковая во всех сценах выпуска."""
    bg = sky().move_to(UP * 1)
    s = sun().move_to([5.2, 2.7, 0])
    clouds = VGroup(cloud(1.0).move_to([-4.5, 2.8, 0]), cloud(0.7).move_to([1.5, 3.2, 0]))
    ground = Ground(width=26, surface_y=SURFACE, soil=SOIL)
    trees = VGroup(
        tree(2.0).move_to([-6.2, SURFACE, 0], aligned_edge=DOWN),
        tree(2.6, "pine").move_to([-5.2, SURFACE, 0], aligned_edge=DOWN),
        tree(1.7).move_to([5.6, SURFACE, 0], aligned_edge=DOWN),
        tree(2.3, "pine").move_to([6.6, SURFACE, 0], aligned_edge=DOWN),
    )
    return bg, s, clouds, ground, trees


def make_pit():
    pit = Rectangle(width=PIT_W, height=PIT_DEPTH + 0.12, fill_color=P.SKY_BOTTOM, fill_opacity=1,
                    stroke_color=P.INK_SOFT, stroke_width=S.OUTLINE_THIN)
    pit.move_to([0, SURFACE + 0.12 - (PIT_DEPTH + 0.12) / 2, 0])
    return pit


def drift(m, speed):
    m.add_updater(lambda mob, dt: mob.shift(RIGHT * speed * dt))
    return m


class S01EmptyPlot(StudioScene):
    """Крючок: красивый пустой участок и вопрос."""

    def construct(self):
        bg, s, clouds, ground, trees = make_plot()
        self.add(bg, ground)
        self.camera.frame.set(width=12).move_to([0, 0.3, 0])
        with self.beat("hook") as b:
            self.play(FadeIn(s, scale=0.6), *[drift(c, 0.12) and FadeIn(c) for c in clouds], run_time=b.share(0.15))
            self.play(LaggedStart(*[A.pop_in(t) for t in trees], lag_ratio=0.3), run_time=b.share(0.3))
            self.play(self.cam_to([0, 0.0, 0], width=14.2, run_time=b.rest(0.5)))
        with self.beat("question") as b:
            q = Plate("С чего начинается дом?", size=40).move_to([0, 2.2, 0])
            mark = label("?", size=120, color=P.ACCENT).move_to([0, 0.2, 0])
            self.play(FadeIn(q, shift=DOWN * 0.2), A.pop_in(mark), run_time=b.share(0.3))
            self.play(mark.animate.scale(1.12), rate_func=there_and_back, run_time=b.share(0.25))
            self.play(FadeOut(q), FadeOut(mark), run_time=b.rest(0.4))


class S02Underground(StudioScene):
    """Под землёй: слои грунта, котлован, песчаная подушка."""

    def construct(self):
        bg, s, clouds, ground, trees = make_plot()
        self.add(bg, s, clouds, ground, trees)
        with self.beat("below") as b:
            self.play(self.cam_to([0, -2.0, 0], width=12, run_time=b.rest(1)))
        with self.beat("layers") as b:
            labels = VGroup(*[Plate(name, size=24).move_to([-4.4, ground.layers[name][0].get_center()[1], 0])
                              for name, *_ in SOIL])
            labels[-1].move_to([-4.4, ground.layers["Песок"][0].get_top()[1] - 0.5, 0])
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.3) for l in labels], lag_ratio=0.35),
                      run_time=b.share(0.55))
            self.play(*[l.animate.set_opacity(0.0) for l in labels[1:]], labels[0].animate.scale(1.15),
                      run_time=b.rest(0.6))
        with self.beat("dig") as b:
            exc = Excavator(scale=0.62).move_to([-9, SURFACE + 0.02, 0], aligned_edge=DOWN)
            self.add(exc)
            self.play(self.cam_to([0, -0.6, 0], width=13, run_time=b.share(0.2)),
                      exc.animate.move_to([-4.1, SURFACE + 0.02, 0], aligned_edge=DOWN),
                      FadeOut(labels[0]), run_time=b.share(0.25))
            pit = make_pit()
            # ковш опускается, грунт уходит, ковш поднимается — дважды
            for k in range(2):
                self.play(exc.pose(boom=-24, stick=18, bucket=15), run_time=b.share(0.07))
                self.play(exc.pose(bucket=-70), A.remove_soil(pit) if k == 0 else Wait(), run_time=b.share(0.1))
                self.play(exc.pose(boom=10, stick=25, bucket=-80), run_time=b.share(0.07))
            self.play(exc.pose(boom=0, stick=0, bucket=0), run_time=b.share(0.06))
            self.play(exc.animate.shift(LEFT * 5), run_time=b.rest(0.6))
        with self.beat("cushion") as b:
            cushion = House(SPEC, base=(0, SURFACE, 0)).cushion
            self.play(A.pour(cushion), run_time=b.share(0.35))
            c = Callout("Песчаная подушка", cushion.get_center() + RIGHT * 1.6, direction=DOWN + RIGHT, length=0.9)
            self.play(c.appear(run_time=b.share(0.3)))
            self.play(FadeOut(c), run_time=b.rest(0.4))


class S03BuildHouse(StudioScene):
    """Фундамент, стены, перекрытие, крыша."""

    def construct(self):
        bg, s, clouds, ground, trees = make_plot()
        house = House(SPEC, base=(0, SURFACE, 0))
        pit = make_pit()
        self.add(bg, s, clouds, ground, trees, pit, house.cushion)
        self.camera.frame.set(width=13).move_to([0, -0.6, 0])
        with self.beat("foundation") as b:
            self.play(A.pour(house.foundation), run_time=b.share(0.35))
            self.play(Create(house.rebar), run_time=b.share(0.2))
            dim = Dimension(house.foundation.get_corner(DR), house.foundation.get_corner(UR), "бетон + арматура",
                            offset=-0.35, size=22)
            self.play(FadeIn(dim), run_time=b.share(0.15))
            self.play(FadeOut(dim), self.cam_to([0, 0.6, 0], width=12, run_time=b.rest(0.5)))
        with self.beat("walls") as b:
            self.play(A.build_rows(house.walls, run_time=b.share(0.75)))
            hl = SurroundingRectangle(VGroup(*house.walls[3:5]), color=P.ACCENT, buff=0.04, stroke_width=4)
            self.play(Create(hl), run_time=b.share(0.12))
            self.play(FadeOut(hl), run_time=b.rest(0.3))
        with self.beat("roof") as b:
            self.play(A.drop_in(house.slab, run_time=b.share(0.15)))
            self.play(FadeIn(house.gable), LaggedStart(*[Create(l) for l in house.roof_frame], lag_ratio=0.2),
                      self.cam_to([0, 1.0, 0], width=11, run_time=b.share(0.3)), run_time=b.share(0.3))
            self.play(LaggedStart(*[A.drop_in(p, height=0.4) for p in house.roof_cover], lag_ratio=0.4),
                      run_time=b.share(0.25))
            self.play(LaggedStart(*[A.pop_in(w) for w in house.windows], A.pop_in(house.door), lag_ratio=0.3),
                      run_time=b.rest(0.5))
        with self.beat("final") as b:
            self.play(self.cam_to([0, 0.2, 0], width=14.2, run_time=b.share(0.5)))
            self.play(self.cam_to(house.walls[4].get_center() + LEFT * 2.2, width=4.5, run_time=b.rest(0.8)))
