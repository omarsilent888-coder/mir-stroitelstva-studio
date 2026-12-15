"""Выпуск 3: «Откуда берутся трещины в стенах». Ведущий — Серёга. Тексты — в episode.yaml."""
import numpy as np
from manim import *  # noqa: F401,F403

from studio.scene import StudioScene
from studio.style import P, S, FONT, c
from studio.objects import Hero, sky, sun, cloud, tree, room, soil_column, rebar_mesh
from studio.graphics import Plate, Callout, Dimension, label
from studio import anim as A, fx

FLOOR = -2.6
GROUND = -1.6
INK2 = dict(stroke_color=P.INK, stroke_width=2.2)
PLASTER = c("#F3E3C3")


def wplate(text, size=28, color=None):
    return Plate(text, size=size, color=color)


def host(scene, x, size=2.7, facing=1, floor=FLOOR):
    h = Hero(size, "seryoga", facing=facing)
    h.shift(np.array([x, floor, 0]) - h.anchor)
    scene.add(h)
    h.alive(scene)
    return h


def crack_path(start, end, seed=0, jag=0.12, n=9):
    """Ломаная трещина от start к end."""
    rng = np.random.default_rng(seed)
    start, end = np.array(start, float), np.array(end, float)
    v = end - start
    nrm = np.array([-v[1], v[0], 0]) / (np.linalg.norm(v) or 1)
    pts = [start + v * t + nrm * (rng.uniform(-jag, jag) if 0 < t < 1 else 0) for t in np.linspace(0, 1, n)]
    return VMobject(stroke_color=c("#3B2F2F"), stroke_width=4).set_points_as_corners(pts)


def outdoor(scene, ground_y=GROUND):
    bg = sky().move_to(UP * 1).scale(1.4)
    g = Rectangle(width=40, height=10, fill_color=P.LOAM, fill_opacity=1, stroke_width=0).move_to([0, ground_y - 5, 0])
    grass = Rectangle(width=40, height=0.18, fill_color=P.GRASS, fill_opacity=1, stroke_width=0).move_to([0, ground_y - 0.05, 0])
    hills = fx.hills(40, ground_y, c("#B9DDB0"), 1.6, seed=4)
    scene.add(bg, hills, g, grass)
    return VGroup(bg, hills, g, grass)


def elevation(width=6.0, height=3.0, base=(0, GROUND, 0)):
    """Фасад дома (с большим числом точек, чтобы его можно было «гнуть»)."""
    bx, by = base[0], base[1]
    found = Rectangle(width=width + 0.3, height=0.5, fill_color=P.CONCRETE, fill_opacity=1, **INK2).move_to([bx, by + 0.25 - 0.2, 0])
    wall = Rectangle(width=width, height=height, fill_color=PLASTER, fill_opacity=1, **INK2).move_to([bx, by + 0.3 + height / 2, 0])
    wall.insert_n_curves(60)
    found.insert_n_curves(40)
    wins = VGroup(*[VGroup(Rectangle(width=0.95, height=1.05, fill_color=P.GLASS, fill_opacity=1, stroke_color=c("#FFFFFF"), stroke_width=5),
                           Line(UP * 0.52, DOWN * 0.52, stroke_color=c("#FFFFFF"), stroke_width=4)).move_to([bx + x, by + 0.3 + height * 0.58, 0])
                    for x in (-width * 0.3, width * 0.3)])
    door = Rectangle(width=0.8, height=1.6, fill_color=P.WOOD, fill_opacity=1, **INK2).move_to([bx, by + 0.3 + 0.8, 0])
    roof = Polygon([bx - width / 2 - 0.4, by + 0.3 + height, 0], [bx + width / 2 + 0.4, by + 0.3 + height, 0], [bx, by + 0.3 + height + 1.6, 0],
                   fill_color=P.ROOF, fill_opacity=1, **INK2)
    roof.insert_n_curves(30)
    g = VGroup(found, wall, wins, door, roof)
    g.found, g.wall, g.wins, g.door, g.roof = found, wall, wins, door, roof
    return g


class S01Hook(StudioScene):
    def construct(self):
        self.add(room(floor_y=FLOOR))
        self.camera.frame.set(width=11).move_to([0.8, 0.5, 0])
        self.drift(0.01)
        pic = VGroup(Rectangle(width=1.6, height=1.1, fill_color=c("#A8DADC"), fill_opacity=1, stroke_color=P.WOOD_DARK, stroke_width=8),
                     Polygon([-0.6, -0.4, 0], [0, 0.3, 0], [0.6, -0.4, 0], fill_color=P.GRASS, fill_opacity=1, stroke_width=0)).move_to([-2.0, 1.6, 0])
        self.add(pic)
        cr = crack_path([2.6, 3.4, 0], [3.4, 0.2, 0], seed=3, jag=0.15, n=12)
        hero = host(self, -5.5)
        self.cue_table = {"question": [("штукатурка", "shrug", None), ("опасны", "point", None)]}
        with self.beat("crack") as b:
            self.play(hero.walk_to(-0.6, run_time=b.until("замечаете", minimum=1.0)), run_time=b.until("замечаете", minimum=1.0))
            self.at("трещину", lead=0.4)
            self.sfx("crack")
            self.play(Create(cr), self.punch([3.0, 1.8, 0], 5.5), run_time=0.6)
            self.play(hero.gesture("surprise", 0.8), run_time=0.8)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("question") as b:
            self.at("штукатурка", lead=0.3)
            q1 = wplate("просто штукатурка?", 26, P.OK).move_to([1.2, 3.0, 0])
            self.sfx("pop")
            self.play(self.cam_to([1.4, 0.9, 0], 9, run_time=0.5), A.pop_in(q1), run_time=0.5)
            self.at("разрушаться", lead=0.3)
            q2 = wplate("дом разрушается?!", 26, P.BAD).move_to([3.6, 2.3, 0])
            self.sfx("buzz", gain_db=-6)
            self.play(A.pop_in(q2), fx.shake(self, 0.04, 0.3), run_time=0.5)
            self.at("разберёмся", lead=0.3)
            title = wplate("Трещины в стенах: какие опасны?", 32).move_to([1.4, 2.9, 0]).set_z_index(60)
            self.sfx("rise", gain_db=-8)
            self.play(FadeOut(q1), FadeOut(q2), A.pop_in(title), run_time=0.6)
            self.sfx("ding", delay=0.1)
            self.play(Wait(), run_time=b.rest(0.2))


class S02Moves(StudioScene):
    def construct(self):
        outdoor(self)
        self.camera.frame.set(width=14).move_to([0.5, 1.0, 0])
        self.drift(0.008)
        house = elevation().move_to([1.4, GROUND + 1.9, 0])
        house.shift(UP * (GROUND - 0.2 - house.found.get_bottom()[1]))
        self.add(house)
        hero = host(self, -4.4, 2.0, floor=GROUND)
        self.cue_table = {"alive": [("кажется", "shrug", None), ("двигается", "explain", None)],
                          "forces": [("Оседает", "point", "thud"), ("жары", "point", None), ("холода", "point", "wind"), ("влагу", "point", "water")],
                          "break": [("выдерживает", "no", None), ("трещина", "point", None)]}
        with self.beat("alive") as b:
            self.at("двигается", lead=0.2)
            breath = ValueTracker(0)
            base = house.copy()
            house.add_updater(lambda m: m.become(base.copy().stretch(1 + 0.012 * np.sin(breath.get_value()), 0)
                                                 .stretch(1 + 0.012 * np.cos(breath.get_value()), 1, about_edge=DOWN)))
            self.play(breath.animate.set_value(4 * PI), run_time=max(1.0, b.rest(0.2)), rate_func=linear)
            house.clear_updaters()
        icons = []
        with self.beat("forces") as b:
            spots = [(-3.6, 4.2, 0), (-0.8, 4.2, 0), (2.0, 4.2, 0), (4.8, 4.2, 0)]
            # оседает
            self.at("Оседает", lead=0.2)
            ar = Arrow([1.4, GROUND + 1.0, 0], [1.4, GROUND - 0.6, 0], buff=0, color=P.ACCENT, stroke_width=8)
            i1 = wplate("оседает", 22).move_to(spots[0])
            self.play(GrowArrow(ar), house.animate.shift(DOWN * 0.08), A.pop_in(i1), run_time=0.5)
            self.at("жары", lead=0.3)
            sn = sun().scale(0.6).move_to([6.6, 2.4, 0])
            i2 = wplate("жара: длиннее", 22, P.HEAT).move_to(spots[1])
            self.play(FadeIn(sn, scale=0.5), A.pop_in(i2), house.animate.stretch(1.04, 0), FadeOut(ar), run_time=0.5)
            self.at("холода", lead=0.3)
            flake = Star(n=6, outer_radius=0.4, inner_radius=0.12, color=P.COLD, fill_opacity=1).move_to([6.6, 2.4, 0])
            i3 = wplate("холод: короче", 22, P.COLD).move_to(spots[2])
            self.play(ReplacementTransform(sn, flake), A.pop_in(i3), house.animate.stretch(1 / 1.04 / 1.03, 0), run_time=0.5)
            self.at("влагу", lead=0.3)
            drops = VGroup(*[Dot([x, y, 0], radius=0.07, color=P.WATER) for x, y in ((0.2, 2.2), (1.0, 1.5), (2.3, 2.0), (2.9, 1.0))])
            i4 = wplate("влага", 22, P.WATER).move_to(spots[3])
            self.play(FadeIn(drops, shift=DOWN * 0.4), A.pop_in(i4), house.animate.stretch(1.03, 0), run_time=0.5)
            icons = VGroup(i1, i2, i3, i4, flake, drops)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("break") as b:
            self.play(FadeOut(icons), self.cam_to([1.4, 1.2, 0], 7.5, run_time=0.5), run_time=0.5)
            pins = VGroup(*[VGroup(Rectangle(width=0.35, height=1.8, fill_color=P.INK_SOFT, fill_opacity=1, **INK2)).move_to([x, GROUND + 1.8, 0]) for x in (-1.3, 4.1)])
            self.at("двигаться", lead=0.3)
            self.play(FadeIn(pins, shift=DOWN * 0.3), run_time=0.4)
            push = VGroup(Arrow([0.4, GROUND + 2.6, 0], [-0.6, GROUND + 2.6, 0], buff=0, color=P.BAD, stroke_width=8),
                          Arrow([2.4, GROUND + 2.6, 0], [3.4, GROUND + 2.6, 0], buff=0, color=P.BAD, stroke_width=8))
            self.play(GrowArrow(push[0]), GrowArrow(push[1]), run_time=0.4)
            self.at("трещина", lead=0.3)
            cr = crack_path([1.4, GROUND + 3.3, 0], [1.6, GROUND + 0.4, 0], seed=5, jag=0.12)
            self.sfx("crack")
            self.play(Create(cr), fx.shake(self, 0.04, 0.3), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))


def shrink_net(center, w=4.0, h=2.4, seed=2, cells=16):
    """Сеточка усадочных трещин (полигоны вокруг случайных точек)."""
    rng = np.random.default_rng(seed)
    g = VGroup()
    cx, cy = center[0], center[1]
    xs = np.linspace(cx - w / 2, cx + w / 2, 6)
    ys = np.linspace(cy - h / 2, cy + h / 2, 4)
    jit = lambda: np.array([rng.uniform(-0.15, 0.15), rng.uniform(-0.12, 0.12), 0])
    grid = [[np.array([x, y, 0]) + jit() for x in xs] for y in ys]
    for r in range(len(ys)):
        for k in range(len(xs) - 1):
            g.add(Line(grid[r][k], grid[r][k + 1]))
    for r in range(len(ys) - 1):
        for k in range(len(xs)):
            g.add(Line(grid[r][k], grid[r + 1][k]))
    return g.set_stroke(c("#7A6A55"), 2.2)


class S03Shrink(StudioScene):
    def construct(self):
        self.add(room(floor_y=FLOOR, wall=c("#E9DFCF")))
        self.camera.frame.set(width=11).move_to([0.6, 0.4, 0])
        self.drift(0.01)
        hero = host(self, -4.0)
        self.cue_table = {"dry": [("безобидные", "thumb", None), ("высыхает", "explain", None)],
                          "net": [("сеточка", "point", None), ("косметика", "thumb", "ding")]}
        patch = RoundedRectangle(width=5.0, height=3.2, corner_radius=0.1, fill_color=c("#BFAE95"), fill_opacity=1, **INK2).move_to([1.8, 0.8, 0])
        with self.beat("dry") as b:
            t = wplate("свежая штукатурка", 24).next_to(patch, UP, buff=0.2)
            self.play(FadeIn(patch), A.pop_in(t), run_time=0.5)
            self.at("высыхает", lead=0.2)
            vap = VGroup(*[Line([x, 0.5, 0], [x + 0.1, 1.2, 0], stroke_color=c("#FFFFFF"), stroke_width=4) for x in np.linspace(0.2, 3.4, 6)])
            self.play(LaggedStart(*[l.animate.shift(UP * 1.6).set_opacity(0) for l in vap], lag_ratio=0.1), patch.animate.set_fill(PLASTER),
                      run_time=b.until("сжимается", minimum=0.8))
            self.at("сжимается", lead=0.2)
            arrows = VGroup(*[Arrow(patch.get_center() + v * 2.6, patch.get_center() + v * 2.0, buff=0, color=P.ACCENT, stroke_width=6) for v in (LEFT, RIGHT)])
            self.play(GrowArrow(arrows[0]), GrowArrow(arrows[1]), patch.animate.stretch(0.985, 0), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("net") as b:
            net = shrink_net(patch.get_center(), 4.6, 2.8)
            self.at("сеточка", lead=0.3)
            self.sfx("crack", gain_db=-6)
            self.play(FadeOut(arrows), FadeOut(t), LaggedStart(*[Create(l) for l in net], lag_ratio=0.02), self.punch(patch, 7.5), run_time=0.9)
            self.at("луже", lead=0.4)
            mud = VGroup(Ellipse(width=2.4, height=1.0, fill_color=c("#A98B6A"), fill_opacity=1, stroke_width=0),
                         shrink_net(ORIGIN, 2.0, 0.8, seed=7).scale(0.9)).move_to([1.8, -1.8, 0])
            self.play(FadeIn(mud, shift=UP * 0.3), run_time=0.5)
            self.at("угрожает", lead=0.3)
            ok = wplate("не опасно — косметика", 26, P.OK).move_to([1.8, 2.4, 0])
            self.play(A.pop_in(ok), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))


class S04Thermal(StudioScene):
    def construct(self):
        outdoor(self)
        self.camera.frame.set(width=13).move_to([0.6, 0.8, 0])
        self.drift(0.006)
        hero = host(self, -5.0, 2.0, floor=GROUND)
        self.cue_table = {"heat": [("температурные", "explain", None)], "joint": [("сантиметра", "surprise", None), ("швами", "point", "click")]}
        wall = VGroup(*[Rectangle(width=0.8, height=0.4, fill_color=P.BRICK, fill_opacity=1, stroke_color=c("#E8D5C4"), stroke_width=2)
                        .move_to([x + (0.4 if r % 2 else 0), GROUND + 0.2 + r * 0.4, 0]) for r in range(6) for x in np.arange(-3.0, 5.0, 0.8)])
        self.add(wall)
        L0, R0 = wall.get_left()[0], wall.get_right()[0]
        with self.beat("heat") as b:
            self.at("Летом", lead=0.2)
            sn = sun(0.9).move_to([5.2, 3.6, 0])
            th = wplate("+35°", 30, P.HEAT).move_to([0.8, 3.4, 0])
            self.play(FadeIn(sn), A.pop_in(th), run_time=0.4)
            arr = VGroup(Arrow([L0 + 0.6, GROUND + 2.9, 0], [L0 - 0.4, GROUND + 2.9, 0], buff=0, color=P.HEAT, stroke_width=7),
                         Arrow([R0 - 0.6, GROUND + 2.9, 0], [R0 + 0.4, GROUND + 2.9, 0], buff=0, color=P.HEAT, stroke_width=7))
            self.play(wall.animate.stretch(1.035, 0), GrowArrow(arr[0]), GrowArrow(arr[1]), run_time=0.8)
            self.at("зимой", lead=0.2)
            fl = Star(n=6, outer_radius=0.4, inner_radius=0.12, color=P.COLD, fill_opacity=1).move_to(sn)
            th2 = wplate("−25°", 30, P.COLD).move_to(th)
            arr2 = VGroup(Arrow([L0 - 0.5, GROUND + 2.9, 0], [L0 + 0.5, GROUND + 2.9, 0], buff=0, color=P.COLD, stroke_width=7),
                          Arrow([R0 + 0.5, GROUND + 2.9, 0], [R0 - 0.5, GROUND + 2.9, 0], buff=0, color=P.COLD, stroke_width=7))
            self.sfx("wind", gain_db=-6, dur=1.5)
            self.play(ReplacementTransform(sn, fl), ReplacementTransform(th, th2), ReplacementTransform(arr, arr2),
                      wall.animate.stretch(1 / 1.035 / 1.03, 0), run_time=0.8)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("joint") as b:
            self.at("сантиметра", lead=0.5)
            dim = Dimension([wall.get_right()[0], GROUND + 2.6, 0], [wall.get_right()[0] + 0.5, GROUND + 2.6, 0], "больше 1 см", offset=0.4)
            self.play(FadeOut(arr2), FadeIn(dim), run_time=0.4)
            self.at("деформационными", lead=0.3)
            left = VGroup(*[m for m in wall if m.get_x() < 1.0])
            right = VGroup(*[m for m in wall if m.get_x() >= 1.0])
            seal = Rectangle(width=0.16, height=2.4, fill_color=c("#4A4E69"), fill_opacity=1, stroke_width=0).move_to([1.0 + 0.1, GROUND + 1.4, 0])
            self.play(FadeOut(dim), right.animate.shift(RIGHT * 0.2), FadeIn(seal), FadeOut(fl), FadeOut(th2), run_time=0.5)
            cj = Callout("деформационный шов", seal.get_top(), direction=UP + RIGHT, length=0.7, size=22)
            self.play(cj.appear(run_time=0.5))
            self.at("независимо", lead=0.3)
            self.play(left.animate.shift(LEFT * 0.1), right.animate.shift(RIGHT * 0.1), rate_func=there_and_back, run_time=0.8)
            self.play(left.animate.shift(RIGHT * 0.08), right.animate.shift(LEFT * 0.08), rate_func=there_and_back, run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.2))


def bend(cx_soft, k):
    """Правая часть дома оседает: смещение растёт к правому краю."""
    def f(p):
        d = max(0.0, p[0] - cx_soft)
        return p + DOWN * k * d ** 1.5
    return f


class S05Settle(StudioScene):
    def construct(self):
        outdoor(self)
        self.camera.frame.set(width=12).move_to([1.0, 0.4, 0])
        self.drift(0.006)
        house = elevation().move_to([1.4, 0, 0])
        house.shift(UP * (GROUND - 0.2 - house.found.get_bottom()[1]))
        self.add(house)
        hero = host(self, -4.4, 2.0, floor=GROUND)
        self.cue_table = {"soft": [("серьёзные", "explain", None), ("мягче", "point", None)],
                          "sink": [("оседает", "surprise", "thud"), ("наискосок", "point", "crack")],
                          "read": [("направлению", "think", None), ("проседает", "point", None)]}
        soft = Ellipse(width=3.6, height=1.6, fill_color=c("#5B4A3A"), fill_opacity=0.85, stroke_width=0).move_to([3.8, GROUND - 1.2, 0])
        soft_t = wplate("мягкий грунт", 22).move_to([3.8, GROUND - 1.2, 0])
        with self.beat("soft") as b:
            self.at("серьёзные", lead=0.2)
            tt = wplate("Осадочные трещины", 30, P.BAD).move_to([1.4, 2.8, 0])
            self.play(A.pop_in(tt), self.cam_to([1.4, 0.0, 0], 12, run_time=0.5), run_time=0.5)
            self.at("мягче", lead=0.3)
            self.play(FadeIn(soft), FadeIn(soft_t), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("sink") as b:
            self.at("оседает", lead=0.2)
            arr = Arrow([4.2, GROUND + 0.9, 0], [4.2, GROUND - 0.1, 0], buff=0, color=P.BAD, stroke_width=8)
            self.play(GrowArrow(arr), house.animate.apply_function(bend(1.0, 0.09)), run_time=1.0)
            self.at("наискосок", lead=0.3)
            wr = house.wins[1]
            corner = wr.get_corner(UL)
            cr = crack_path(corner, corner + np.array([-1.0, 1.1, 0]), seed=9, jag=0.08, n=8)
            cr2 = crack_path(wr.get_corner(DR), wr.get_corner(DR) + np.array([0.6, -0.9, 0]), seed=4, jag=0.06, n=6)
            self.play(FadeOut(tt), Create(cr), Create(cr2), self.punch(corner + np.array([-0.4, 0.4, 0]), 6.0), run_time=0.7)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("read") as b:
            self.at("направлению", lead=0.3)
            wide = Polygon(corner + np.array([-1.0, 1.1, 0]), corner + np.array([-0.85, 1.15, 0]), corner, fill_color=c("#3B2F2F"), fill_opacity=1, stroke_width=0)
            self.play(FadeIn(wide), Indicate(cr, color=P.BAD), run_time=0.6)
            self.at("проседает", lead=0.3)
            tag = wplate("оседает эта сторона", 22, P.BAD).move_to([4.0, GROUND + 3.2, 0])
            self.play(self.cam_to([1.4, 0.4, 0], 12, run_time=0.5), A.pop_in(tag), Indicate(arr, color=P.BAD), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.2))


class S06Heave(StudioScene):
    def construct(self):
        outdoor(self)
        self.camera.frame.set(width=11).move_to([0.6, -0.8, 0])
        self.drift(0.006)
        found = Rectangle(width=4.0, height=1.0, fill_color=P.CONCRETE, fill_opacity=1, **INK2).move_to([1.6, GROUND - 0.3, 0])
        wall = Rectangle(width=3.6, height=2.0, fill_color=PLASTER, fill_opacity=1, **INK2).next_to(found, UP, buff=0)
        bldg = VGroup(found, wall)
        self.add(bldg)
        hero = host(self, -3.6, 1.8, floor=GROUND)
        self.cue_table = {"freeze": [("пучение", "explain", None), ("приподнимает", "surprise", None)], "thaw": [("год", "shrug", None)]}
        frost = DashedLine([-6, GROUND - 1.4, 0], [8, GROUND - 1.4, 0], color=P.COLD, stroke_width=4)
        ft = label("глубина промерзания", 26, P.COLD).move_to([-1.4, GROUND - 1.75, 0])
        rng = np.random.default_rng(3)
        ice = VGroup(*[Star(n=6, outer_radius=0.1, inner_radius=0.04, color=P.COLD, fill_opacity=1).move_to([x, y, 0])
                       for x, y in zip(rng.uniform(-5, 7, 50), rng.uniform(GROUND - 1.35, GROUND - 0.1, 50))])
        cr = crack_path(wall.get_top() + RIGHT * 0.3, wall.get_center() + RIGHT * 0.5 + DOWN * 0.3, seed=2, jag=0.06, n=6)
        with self.beat("freeze") as b:
            self.play(Create(frost), FadeIn(ft), run_time=0.5)
            self.at("замерзает", lead=0.3)
            self.sfx("wind", gain_db=-6, dur=1.6)
            self.play(LaggedStart(*[GrowFromCenter(i) for i in ice], lag_ratio=0.02), run_time=0.8)
            self.at("приподнимает", lead=0.3)
            ups = VGroup(*[Arrow([x, GROUND - 1.3, 0], [x, GROUND - 0.85, 0], buff=0, color=P.COLD, stroke_width=6) for x in (0.2, 1.6, 3.0)])
            self.play(LaggedStart(*[GrowArrow(a) for a in ups], lag_ratio=0.1), bldg.animate.shift(UP * 0.25).rotate(-0.03), run_time=0.7)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("thaw") as b:
            season = wplate("весна", 26, P.OK).move_to([0.6, 1.6, 0])
            self.at("Весной", lead=0.2)
            self.sfx("water", gain_db=-8, dur=1.2)
            self.play(FadeOut(ups), A.pop_in(season), ice.animate.set_color(P.WATER).scale(0.6), bldg.animate.shift(DOWN * 0.25).rotate(0.03), run_time=0.7)
            self.at("туда-сюда", lead=0.2)
            cyc = b.until("год", nth=2, end=True, minimum=1.2) + 0.3
            n = 3
            for k in range(n):
                self.play(bldg.animate.shift(UP * 0.2).rotate(-0.02), run_time=cyc / (2 * n))
                self.play(bldg.animate.shift(DOWN * 0.2).rotate(0.02), run_time=cyc / (2 * n))
                if k == 1:
                    self.sfx("crack")
                    self.add(cr)
            self.play(Wait(), run_time=b.rest(0.2))


def gypsum_beacon(center, angle=0.0, date="15.12"):
    strip = RoundedRectangle(width=0.55, height=1.6, corner_radius=0.08, fill_color=c("#FFFFFF"), fill_opacity=1, stroke_color=P.INK_SOFT, stroke_width=2)
    txt = Text(date, font=FONT, font_size=18, color=P.INK, weight="BOLD")
    g = VGroup(strip, txt.move_to(strip)).rotate(angle).move_to(center)
    if abs(np.cos(angle)) < 0.5:          # полоска лежит поперёк — подпись держим горизонтально
        txt.rotate(-angle)
    return g


class S07Beacon(StudioScene):
    def construct(self):
        self.add(room(floor_y=FLOOR, wall=c("#E9DFCF")))
        self.camera.frame.set(width=10).move_to([0.8, 0.6, 0])
        self.drift(0.008)
        cr = crack_path([2.2, 3.4, 0], [3.0, -1.6, 0], seed=6, jag=0.12, n=12)
        self.add(cr)
        hero = host(self, -2.6, 2.7)
        self.cue_table = {"how": [("растёт", "think", None), ("маяк", "point", "pop")],
                          "gypsum": [("гипса", "explain", None), ("лопнет", "point", None)],
                          "plastic": [("пластиковые", "point", None), ("миллиметров", "thumb", None)]}
        mid = cr.point_from_proportion(0.45)
        with self.beat("how") as b:
            self.at("маяк", lead=0.3)
            t = wplate("Маяк", 34, P.ACCENT).move_to([0.8, 3.2, 0])
            self.play(A.pop_in(t), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("gypsum") as b:
            self.at("Поперёк", lead=0.2)
            beacon = gypsum_beacon(mid, angle=PI / 2 - 0.15)
            self.sfx("block", gain_db=-4)
            self.play(self.punch(mid, 5.0), GrowFromCenter(beacon), run_time=0.6)
            self.at("дату", lead=0.2)
            self.play(Indicate(beacon[1], color=P.ACCENT), run_time=0.5)
            self.at("лопнет", lead=0.6)
            later = wplate("через месяц", 22).move_to(mid + UP * 1.3)
            self.play(A.pop_in(later), run_time=0.3)
            gap = crack_path(beacon.get_top() + DOWN * 0.1 + LEFT * 0.0, beacon.get_bottom() + UP * 0.1, seed=11, jag=0.05, n=6)
            gap.move_to(beacon).rotate(PI / 2 - 0.15).set_stroke(P.BAD, 5)
            self.sfx("crack")
            self.play(Create(gap), fx.shake(self, 0.03, 0.3), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("plastic") as b:
            self.at("пластиковые", lead=0.3)
            mid2 = cr.point_from_proportion(0.8)
            base_pl = VGroup(Rectangle(width=1.3, height=0.9, fill_color=c("#FFFFFF"), fill_opacity=0.95, stroke_color=P.INK, stroke_width=2),
                             *[Line([-0.5 + i * 0.1, 0.45, 0], [-0.5 + i * 0.1, 0.45 - (0.18 if i % 5 == 0 else 0.1), 0], stroke_color=P.INK, stroke_width=1.5) for i in range(11)]
                             ).move_to(mid2 + LEFT * 0.45)
            top_pl = VGroup(Rectangle(width=1.1, height=0.7, fill_color=c("#FFD166"), fill_opacity=0.55, stroke_color=P.INK, stroke_width=2),
                            Line(UP * 0.35, DOWN * 0.35, stroke_color=P.BAD, stroke_width=3)).move_to(mid2 + RIGHT * 0.15)
            self.play(FadeOut(later), self.cam_to(mid2, 4.5, run_time=0.5), FadeIn(base_pl), FadeIn(top_pl), run_time=0.5)
            self.at("миллиметров", lead=0.5)
            mm = wplate("2 мм", 22, P.BAD).next_to(base_pl, UP, buff=0.15)
            self.play(top_pl.animate.shift(RIGHT * 0.2), A.pop_in(mm), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.2))


class S08Verdict(StudioScene):
    def construct(self):
        self.add(room(floor_y=FLOOR, wall=c("#E9DFCF")))
        self.camera.frame.set(width=12).move_to([0.6, 0.6, 0])
        self.drift(0.006)
        divider = Line([0.6, -3, 0], [0.6, 4.5, 0], stroke_color=P.INK_SOFT, stroke_width=4)
        self.add(divider)
        hero = host(self, -4.8, 2.3)
        self.cue_table = {"ok": [("цел", "thumb", None), ("заделать", "explain", None)], "bad": [("лопнул", "surprise", None), ("замазывайте", "no", "buzz")]}
        crL = crack_path([-1.6, 2.6, 0], [-1.2, -0.6, 0], seed=1, jag=0.1)
        crR = crack_path([3.0, 2.6, 0], [3.4, -0.6, 0], seed=2, jag=0.1)
        bL = gypsum_beacon(crL.point_from_proportion(0.5), PI / 2)
        bR = gypsum_beacon(crR.point_from_proportion(0.5), PI / 2)
        self.add(crL, crR, bL, bR)
        with self.beat("ok") as b:
            months = ValueTracker(0)
            cal = always_redraw(lambda: wplate(f"прошло месяцев: {int(months.get_value())}", 22).move_to([-1.4, 3.6, 0]))
            self.add(cal)
            self.play(months.animate.set_value(4), run_time=b.until("остановилась", minimum=1.0), rate_func=linear)
            self.sfx("ding")
            okm = wplate("маяк цел ✓", 24, P.OK).move_to([-1.4, 0.1 - 1.2, 0])
            self.play(A.pop_in(okm), run_time=0.4)
            self.at("заделать", lead=0.3)
            fill = crL.copy().set_stroke(PLASTER, 12)
            self.play(Create(fill), FadeOut(bL), run_time=0.7)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("bad") as b:
            self.at("лопнул", lead=0.3)
            g = crack_path(bR.get_left(), bR.get_right(), seed=3, jag=0.06, n=5).set_stroke(P.BAD, 5)
            self.sfx("crack")
            self.play(Create(g), run_time=0.3)
            badm = wplate("маяк лопнул", 24, P.BAD).move_to([3.2, -1.1, 0])
            self.play(A.pop_in(badm), run_time=0.3)
            self.at("специалиста", lead=0.3)
            eng = Hero(2.0, "tyoma", facing=-1)
            eng.shift(np.array([5.2, FLOOR, 0]) - eng.anchor)
            self.play(FadeIn(eng, shift=LEFT * 0.5), run_time=0.5)
            self.at("причину", lead=0.3)
            mag = VGroup(Circle(radius=0.4, stroke_color=P.INK, stroke_width=6, fill_color=c("#BDE0FE"), fill_opacity=0.4),
                         Line([0.28, -0.28, 0], [0.75, -0.75, 0], stroke_color=P.INK, stroke_width=9)).move_to([3.4, -2.1, 0])
            self.play(FadeIn(mag), mag.animate.shift(RIGHT * 0.5), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.2))


class S09Prevent(StudioScene):
    def construct(self):
        outdoor(self)
        self.camera.frame.set(width=12).move_to([0.8, 0.8, 0])
        self.drift(0.006)
        hero = host(self, -4.5, 2.2, floor=GROUND)
        self.cue_table = {"rules": [("предупреждать", "explain", None), ("грунт", "point", "pop"), ("фундамент", "point", "pop"),
                                    ("армировать", "point", "pop"), ("воду", "point", "pop")]}
        items = [("изучить\nгрунт", soil_column([(P.TOPSOIL, 0.3), (P.LOAM, 0.5), (P.CLAY, 0.5), (P.SAND, 0.4)], 0.5)),
                 ("правильный\nфундамент", Rectangle(width=1.4, height=0.35, fill_color=P.CONCRETE, fill_opacity=1, **INK2)),
                 ("армировать\nкладку", VGroup(*[Line([-0.7, y, 0], [0.7, y, 0], stroke_color=P.REBAR, stroke_width=5) for y in (-0.2, 0.2)],
                                              *[Rectangle(width=0.6, height=0.3, fill_color=P.AERATED, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5)
                                                .move_to([x, 0, 0]) for x in (-0.35, 0.35)])),
                 ("отвести\nводу", VGroup(Line([-0.6, 0.4, 0], [0.6, 0.4, 0], stroke_color=P.METAL, stroke_width=8),
                                         Arrow([0.6, 0.3, 0], [0.9, -0.5, 0], buff=0, color=P.WATER, stroke_width=6)))]
        cards = VGroup()
        for i, (t, icon) in enumerate(items):
            card = VGroup(RoundedRectangle(width=2.4, height=2.4, corner_radius=0.2, fill_color=P.PAPER, fill_opacity=0.96, **INK2))
            icon.move_to(card[0].get_center() + UP * 0.35)
            card.add(icon, label(t, 22).move_to(card[0].get_center() + DOWN * 0.75))
            cards.add(card)
        cards.arrange(RIGHT, buff=0.25).scale(0.92).move_to([1.6, 1.2, 0])
        with self.beat("rules") as b:
            for card, w in zip(cards, ("грунт", "фундамент", "армировать", "воду")):
                self.at(w, lead=0.25)
                self.play(A.pop_in(card), run_time=0.4)
            self.sfx("ding")
            self.play(Wait(), run_time=b.rest(0.2))


class S10Outro(StudioScene):
    def construct(self):
        self.add(room(floor_y=FLOOR))
        self.camera.frame.set(width=11).move_to([0.4, 0.6, 0])
        self.drift(0.008)
        hero = host(self, -2.4, 2.8)
        self.cue_table = {"sum": [("письмо", "point", "pop"), ("прочитать", "thumb", None), ("комментариях", "wave", "ding", 1.6)]}
        env = VGroup(Rectangle(width=2.6, height=1.7, fill_color=c("#FFFFFF"), fill_opacity=1, **INK2),
                     Polygon([-1.3, 0.85, 0], [0, -0.1, 0], [1.3, 0.85, 0], fill_color=c("#F1F1F1"), fill_opacity=1, **INK2)).move_to([2.2, 1.4, 0])
        cr = crack_path(env.get_corner(UL) + RIGHT * 0.5, env.get_corner(DR) + LEFT * 0.6, seed=8, jag=0.08).set_stroke(c("#3B2F2F"), 3)
        with self.beat("sum") as b:
            self.at("письмо", lead=0.3)
            self.play(A.pop_in(env), run_time=0.4)
            self.play(Create(cr), run_time=0.5)
            self.at("комментариях", lead=0.3)
            sub = wplate("Мир строительства — подписывайтесь!", 28).move_to([1.6, 3.2, 0])
            self.play(A.pop_in(sub), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.3))
