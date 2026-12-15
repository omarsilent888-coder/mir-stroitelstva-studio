"""Выпуск 1: «Как построить дом на пустом участке». 15 сцен, тексты — в episode.yaml."""
import numpy as np
from manim import *  # noqa: F401,F403

from studio.scene import StudioScene
from studio.style import P, S, FONT, c
from studio.objects import (Hero, sky, sun, cloud, tree, Ground, House, HouseSpec, Excavator, Bulldozer,
                            MixerTruck, DrillRig, VibroPlate, Person, soil_pile, soil_column, formwork,
                            rebar_mesh, snow_cap, grass_top, tree_top, BatterBoards, house_top)
from studio.graphics import Plate, Callout, Dimension, Flow, label
from studio import anim as A
from studio import fx

# ---------------------------------------------------------------- декорация выпуска
SURFACE = -1.2
SOIL = [
    ("Почва", P.TOPSOIL, 0.4),
    ("Суглинок", P.LOAM, 0.9),
    ("Глина", P.CLAY, 1.0),
    ("Песок", P.SAND, 2.6),
]
SPEC = HouseSpec()
TOPSOIL_H = 0.4
STRIP_W = 8.2                         # зона снятия плодородного слоя
STRIP_Y = SURFACE - TOPSOIL_H         # уровень после снятия слоя
PIT_W = SPEC.width + 0.9
PIT_BOTTOM = SURFACE - SPEC.found_depth - SPEC.cushion_h
PILE_X = 5.4


def drift(m, speed):
    m.add_updater(lambda mob, dt: mob.shift(RIGHT * speed * dt))
    return m


def site(stage=0, sunset=False):
    """Участок в разрезе на нужном этапе стройки. Возвращает словарь объектов (в порядке слоёв)."""
    d = {}
    d["bg"] = sky().move_to(UP * 1)
    if sunset:
        d["bg"].set_fill(color=[c("#FFD6A5"), c("#F4A261"), c("#6D597A")], opacity=1)
    d["sun"] = sun().move_to([5.2, 2.7, 0] if not sunset else [4.2, 0.6, 0])
    d["clouds"] = VGroup(cloud(1.0).move_to([-4.5, 2.8, 0]), cloud(0.7).move_to([1.5, 3.2, 0]))
    d["ground"] = Ground(width=26, surface_y=SURFACE, soil=SOIL)
    d["trees"] = VGroup(
        tree(2.0).move_to([-6.6, SURFACE, 0], aligned_edge=DOWN),
        tree(2.6, "pine").move_to([-5.6, SURFACE, 0], aligned_edge=DOWN),
        tree(1.7).move_to([7.0, SURFACE, 0], aligned_edge=DOWN),
        tree(2.3, "pine").move_to([8.0, SURFACE, 0], aligned_edge=DOWN),
    )
    house = House(SPEC, base=(0, SURFACE, 0))
    d["house"] = house
    if 3 <= stage < 14:
        d["strip"] = strip_rect()
        d["pile"] = soil_pile(2.0, 0.9).move_to([PILE_X, SURFACE + 0.12, 0], aligned_edge=DOWN)
    if 4 <= stage < 14:
        d["pit"] = pit_rect()
    if stage >= 5:
        d["geo"] = geotextile()
        d["cushion"] = house.cushion
    if stage >= 6:
        d["foundation"] = VGroup(house.foundation, house.rebar)
    if stage >= 7:
        d["walls"] = house.walls
        d["lintels"] = house.lintels
    if stage >= 8:
        d["belt"] = belt(house)
        d["slab"] = house.slab
    if stage >= 9:
        d["roof"] = VGroup(house.gable, house.roof_frame, house.roof_cover)
    if stage >= 12:
        d["insulation"] = insulation(house)
    if stage >= 13:
        d["plaster"] = plaster(house)
    if stage >= 10:
        d["openings"] = VGroup(house.windows, house.door)
    if stage >= 14:
        d["apron"] = apron(house)
    return d


def live_backdrop(scene, d, birds=True):
    """Оживить фон: дальние холмы с параллаксом, качание деревьев, облака, птицы."""
    far = fx.hills(40, SURFACE, c("#B9DDB0"), 1.9, seed=4)
    near = fx.hills(40, SURFACE, c("#9ACB8F"), 1.1, seed=9)
    idx = scene.mobjects.index(d["bg"]) + 1 if d["bg"] in scene.mobjects else 0
    scene.mobjects[idx:idx] = [far, near]      # сразу за небом, под землёй и всем остальным
    fx.parallax(scene, far, 0.25)
    fx.parallax(scene, near, 0.5)
    fx.parallax(scene, d["sun"], 0.1)
    for i, t in enumerate(d["trees"]):
        fx.sway(t, 0.025, 0.5 + 0.13 * i, phase=i * 0.7)
    for cl in d["clouds"]:
        drift(cl, 0.15)
    if birds:
        scene.add(fx.birds(3, start=(-8.5, 2.4), velocity=(1.1, 0.06)))
    return far, near


def host(scene, x, stage, facing=1, size=1.15):
    """Ведущий Серёга стоит на земле в точке x (с учётом снятого слоя) и «живёт»: моргает, говорит, жестикулирует."""
    y = STRIP_Y if (3 <= stage < 14 and abs(x) < STRIP_W / 2) else SURFACE
    h = Hero(size, "seryoga", facing=facing)
    h.shift(np.array([x, y, 0]) - h.anchor)
    scene.add(h)
    h.alive(scene)
    return h


def add_site(scene, d, skip=()):
    for k, m in d.items():
        if k not in skip and k != "house":
            scene.add(m)


def strip_rect():
    r = Rectangle(width=STRIP_W, height=TOPSOIL_H + 0.16, fill_color=P.SKY_BOTTOM, fill_opacity=1, stroke_width=0)
    return r.move_to([0, SURFACE + 0.16 - (TOPSOIL_H + 0.16) / 2, 0])


def pit_rect():
    h = STRIP_Y - PIT_BOTTOM + 0.01
    r = Rectangle(width=PIT_W, height=h, fill_color=P.SKY_BOTTOM, fill_opacity=1, stroke_color=P.INK_SOFT,
                  stroke_width=S.OUTLINE_THIN)
    return r.move_to([0, STRIP_Y - h / 2 + 0.005, 0])


def geotextile():
    return Line([-PIT_W / 2, PIT_BOTTOM + 0.02, 0], [PIT_W / 2, PIT_BOTTOM + 0.02, 0], stroke_color="#F4F4F4", stroke_width=6)


def belt(house):
    top_row = house.walls[-1]
    r = Rectangle(width=SPEC.width, height=SPEC.block_h, fill_color=P.CONCRETE, fill_opacity=1,
                  stroke_color=P.INK, stroke_width=S.OUTLINE_THIN).move_to(top_row)
    bar = DashedLine(r.get_left() + RIGHT * 0.1, r.get_right() + LEFT * 0.1, stroke_color=P.REBAR, stroke_width=3, dash_length=0.12)
    return VGroup(r, bar)


def insulation(house):
    h = house.wall_top - house.wall_y0
    t = 0.2
    left = Rectangle(width=t, height=h + SPEC.slab_h, fill_color=P.INSULATION, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
    left.move_to([house.left - t / 2, house.wall_y0 + (h + SPEC.slab_h) / 2, 0])
    right = left.copy().move_to([house.right + t / 2, left.get_center()[1], 0])
    # слой под скатами крыши
    rb = house.wall_top + SPEC.slab_h
    apex = np.array([0, rb + SPEC.roof_h, 0])
    roof_ins = VGroup(
        Polygon([house.left, rb, 0], apex, apex + DOWN * 0.22, [house.left + 0.3, rb, 0]),
        Polygon([house.right, rb, 0], apex, apex + DOWN * 0.22, [house.right - 0.3, rb, 0]),
    ).set_fill(P.INSULATION, 1).set_stroke(P.INK, S.OUTLINE_THIN)
    return VGroup(left, right, roof_ins)


def plaster(house):
    """Фасадная штукатурка поверх кладки (проёмы остаются видны — окна рисуются поверх)."""
    h = house.wall_top - house.wall_y0 + SPEC.slab_h
    r = Rectangle(width=SPEC.width + 0.4, height=h, fill_color=c("#F3E3C3"), fill_opacity=1,
                  stroke_color=P.INK, stroke_width=S.OUTLINE)
    r.move_to([0, house.wall_y0 + h / 2, 0])
    base = Rectangle(width=SPEC.width + 0.45, height=0.35, fill_color=c("#8E7B6B"), fill_opacity=1,
                     stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([0, house.wall_y0 + 0.175, 0])
    return VGroup(r, base)


def apron(house):
    """Отмостка + вернувшийся газон в зоне, где снимали слой."""
    lawn_l = Rectangle(width=(STRIP_W - PIT_W) / 2 + 0.2, height=0.14, fill_color=P.GRASS, fill_opacity=1, stroke_width=0)
    a = Polygon([house.left - 0.25, house.wall_y0 + 0.02, 0], [house.left - 1.0, SURFACE + 0.08, 0],
                [house.left - 1.0, SURFACE - 0.05, 0], [house.left - 0.25, SURFACE - 0.05, 0],
                fill_color=P.CONCRETE, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
    b = a.copy().flip(UP, about_point=ORIGIN)
    return VGroup(a, b)


def sim_snow(scene, n=60, area=(-7, 7, 4.5), seed=1):
    rng = np.random.default_rng(seed)
    flakes = VGroup(*[Dot([rng.uniform(area[0], area[1]), rng.uniform(-1, area[2]), 0], radius=rng.uniform(0.03, 0.06),
                          color="#FFFFFF") for _ in range(n)])

    def fall(m, dt):
        for f in m:
            f.shift(DOWN * dt * 0.8 + RIGHT * dt * 0.1)
            if f.get_center()[1] < -1.2:
                f.shift(UP * 5.7)
    flakes.add_updater(fall)
    return flakes


def caption(text, size=34):
    """Короткая подпись внизу кадра (привязана к кадру камеры)."""
    return Plate(text, size=size)


def pin_to_frame(scene, mob, offset):
    mob.add_updater(lambda m: m.move_to(scene.camera.frame.get_center() + offset * scene.camera.frame.width / 14.22)
                    .set(width=m.width))
    return mob


# ---------------------------------------------------------------- сцены
class S01EmptyPlot(StudioScene):
    """Хук: на словах «полгода» дом вырастает на пустом поле, «рентген» в три точки ровно на словах
    «под землёй / внутри стен / под крышей», перемотка назад и вопрос с вариантами на словах диктора."""

    def construct(self):
        d = site(14)
        house = d["house"]
        self.add(d["bg"], d["sun"], d["clouds"], d["ground"], d["trees"])
        live_backdrop(self, d)
        self.camera.frame.set(width=12).move_to([0, 0.3, 0])
        self.drift(0.015)
        bob = Person(1.0, "builder", tool="hammer").move_to([-5.0, SURFACE, 0], aligned_edge=DOWN)
        ann = Person(1.0, "builder", tool="trowel", facing=-1).move_to([5.0, SURFACE, 0], aligned_edge=DOWN)
        strip, pit = strip_rect(), pit_rect()
        walls = VGroup(house.walls, house.lintels)
        steps = [   # (месяц, объект, анимация, звук, тряска)
            (1, strip, lambda m: A.remove_soil(m), "dig", False),
            (1, pit, lambda m: AnimationGroup(A.remove_soil(m), fx.dust([0, SURFACE, 0], P.LOAM, n=12, spread=1.6)), "dump", False),
            (2, house.cushion, lambda m: A.grow_up(m), "vibro", False),
            (2, d["foundation"], lambda m: A.pour(m), "pour", False),
            (3, walls, lambda m: AnimationGroup(A.build_rows(house.walls, lag=0.12, per_block_lag=0.02), FadeIn(house.lintels)), "block", False),
            (4, VGroup(d["belt"], house.slab), lambda m: A.drop_in(m, 0.8), "thud", True),
            (4, d["roof"], lambda m: A.drop_in(m, 1.2), "thud", True),
            (5, d["plaster"], lambda m: FadeIn(m), "pop", False),
            (5, d["openings"], lambda m: LaggedStart(*[A.pop_in(o) for o in m], lag_ratio=0.15), "click", False),
        ]
        with self.beat("hook") as b:
            self.sfx("birds", gain_db=-4, dur=3)
            title = Plate("Пустое поле", size=34).set_z_index(50)
            title.move_to(self.camera.frame.get_corner(UL) + RIGHT * 2.0 + DOWN * 0.8)
            self.pin(title)
            self.sfx("pop")
            self.play(A.pop_in(title), run_time=0.4)
            self.at("Проходит", lead=0.35)
            month = Plate("Месяц 1", size=30, color=P.ACCENT).set_z_index(50)
            month.move_to(self.camera.frame.get_corner(UR) + LEFT * 1.6 + DOWN * 0.8)
            self.pin(month)
            self.sfx("rise", gain_db=-6)
            self.play(FadeOut(title), FadeIn(bob, shift=RIGHT), FadeIn(ann, shift=LEFT), FadeIn(month), run_time=0.35)
            # стройка «на перемотке» — ровно до слова «дом»
            total = b.until("дом", end=True)
            t_step = max(0.25, total / len(steps))
            for mon, mob, make, snd, hit in steps:
                self.add(mob, bob, ann)
                month.become(Plate(f"Месяц {mon}", size=30, color=P.ACCENT).move_to(month))
                self.sfx(snd, gain_db=-2, dur=t_step + 0.2 if snd in ("vibro", "pour") else None)
                if snd == "block":
                    for k in range(3):
                        self.sfx("block", delay=t_step * k / 3, gain_db=-4)
                anims = [make(mob), bob.work(run_time=t_step), ann.work(run_time=t_step)]
                if hit:
                    anims.append(Succession(Wait(t_step * 0.6), fx.shake(self, 0.05, t_step * 0.4)))
                self.play(*anims, run_time=t_step)
            self.add(d["apron"], bob, ann)
            month.become(Plate("Месяц 6", size=30, color=P.OK).move_to(month))
            self.sfx("ding")
            self.play(FadeOut(strip), FadeOut(pit), FadeIn(d["apron"]), bob.gesture("cheer", 0.8), ann.gesture("cheer", 0.8),
                      run_time=b.until("землёй", lead=0.45, minimum=0.3))
            # «рентген» — каждый наезд ровно на своём слове
            self.drift(0)
            self.play(self.punch([0, SURFACE - 0.3, 0], 5.2), FadeOut(month), run_time=0.35)
            under = Plate("под землёй", size=26).move_to([0, SURFACE - 1.0, 0])
            self.play(A.pop_in(under), house.foundation.animate.set_color(P.ACCENT).set_stroke(P.INK, 2), run_time=0.4)
            self.play(house.foundation.animate.set_fill(P.CONCRETE).set_stroke(P.INK, S.OUTLINE),
                      run_time=b.until("внутри", lead=0.35, minimum=0.2))
            self.play(self.punch([house.left + 1.2, house.wall_y0 + 1.0, 0], 4.2), FadeOut(under), run_time=0.35)
            inside = Plate("внутри стен", size=26).move_to([house.left + 0.8, house.wall_y0 + 0.45, 0])
            self.play(d["plaster"].animate.set_opacity(0.15), A.pop_in(inside), run_time=b.until("под", nth=2, lead=0.35, minimum=0.3))
            self.play(self.punch([0, house.wall_top + 1.0, 0], 5.0), FadeOut(inside), d["plaster"].animate.set_opacity(1),
                      run_time=0.35)
            roofin = Plate("под крышей", size=26).move_to([1.25, house.wall_top + 1.95, 0])
            self.play(house.roof_cover.animate.set_opacity(0.12), A.pop_in(roofin), run_time=b.until("Сейчас", lead=0.1, minimum=0.3))
            # перемотка назад к пустому полю на «Сейчас покажем всё по шагам»
            built = [d["apron"], d["openings"], d["plaster"], d["roof"], house.slab, d["belt"], house.lintels, house.walls,
                     d["foundation"], house.cushion]
            self.sfx("swoosh_down", gain_db=2)
            rew = Plate("◀◀", size=40, color=P.INK).set_z_index(50)
            rew.move_to(self.camera.frame.get_corner(UR) + LEFT * 0.8 + DOWN * 0.6)
            self.add(rew)
            self.play(FadeOut(roofin), self.cam_to([0, 0.2, 0], width=11, run_time=b.rest(0.7)),
                      LaggedStart(*[FadeOut(m, shift=UP * 0.4) for m in built], lag_ratio=0.08), FadeOut(rew), run_time=b.rest(0.7))
            self.remove(*built)
        with self.beat("question") as b:
            self.drift(0.004)
            q = Plate("С чего начинается дом?", size=40).move_to([0, 1.95, 0])
            self.sfx("pop")
            self.play(A.pop_in(q), bob.walk_to(-1.9, run_time=1.2), ann.walk_to(2.2, run_time=1.2),
                      run_time=1.2)
            opts = VGroup(Plate("Кирпич?", size=30), Plate("Бетон?", size=30)).arrange(RIGHT, buff=1.4).move_to([0, 0.9, 0])
            for o, w in zip(opts, ("кирпича", "бетона")):
                self.at(w, lead=0.1)
                self.sfx("pop")
                self.play(A.pop_in(o), bob.gesture("think", 0.5), run_time=0.45)
            self.at("Нет", lead=0.05)
            crosses = VGroup(*[Cross(o, stroke_color=P.BAD, stroke_width=6, scale_factor=0.8) for o in opts])
            self.sfx("buzz")
            self.play(LaggedStart(*[Create(x) for x in crosses], lag_ratio=0.3), ann.gesture("nod", 0.5), run_time=0.45)
            stakes = VGroup(*[Polygon([x - 0.05, SURFACE + 0.6, 0], [x + 0.05, SURFACE + 0.6, 0], [x, SURFACE, 0],
                                      fill_color=P.WOOD, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5) for x in (-1.2, 1.2)])
            rope = Line([-1.2, SURFACE + 0.45, 0], [1.2, SURFACE + 0.45, 0], stroke_color="#FFFFFF", stroke_width=4)
            self.play(FadeOut(opts), FadeOut(crosses), FadeOut(q), self.punch([0, SURFACE + 0.6, 0], 6.5, run_time=b.until("верёвки", lead=0.3, minimum=0.3)),
                      run_time=b.until("верёвки", lead=0.3, minimum=0.3))
            self.sfx("hammer", delay=0.2); self.sfx("hammer", delay=0.45)
            self.play(LaggedStart(*[A.drop_in(st, 0.8, run_time=0.3) for st in stakes], lag_ratio=0.8), bob.work(run_time=0.6), run_time=0.6)
            self.sfx("click")
            self.play(Create(rope), run_time=b.until("колышков", lead=0.05, minimum=0.3))
            tag = Plate("Верёвка и колышки", size=30, color=P.ACCENT).move_to([0, SURFACE + 1.9, 0])
            self.sfx("ding")
            self.play(A.pop_in(tag), ann.gesture("point", 1.0), run_time=max(0.5, min(1.0, b.rest(0.5))))


def pencil(size=1.0):
    """Большой карандаш (остриё в начале координат) — «рисуем дом на земле»."""
    body = Polygon([0.18, 0.3, 0], [0.42, 0.06, 0], [2.0, 1.64, 0], [1.76, 1.88, 0], fill_color=c("#FFD23F"), fill_opacity=1,
                   stroke_color=P.INK, stroke_width=2)
    tip = Polygon([0, 0, 0], [0.42, 0.06, 0], [0.18, 0.3, 0], fill_color=c("#F1C27D"), fill_opacity=1, stroke_color=P.INK, stroke_width=2)
    lead = Polygon([0, 0, 0], [0.13, 0.02, 0], [0.06, 0.1, 0], fill_color=P.INK, fill_opacity=1, stroke_width=0)
    eraser = Polygon([2.0, 1.64, 0], [2.18, 1.82, 0], [1.94, 2.06, 0], [1.76, 1.88, 0], fill_color=c("#EF476F"), fill_opacity=1,
                     stroke_color=P.INK, stroke_width=2)
    return VGroup(body, tip, lead, eraser).scale(size, about_point=ORIGIN)


class S02Layout(StudioScene):
    """Разметка, вид сверху. Каждое событие — на своём слове диктора."""
    BG = P.GRASS

    def construct(self):
        W, H = 5.0, 4.0                                 # дом 10 x 8 м в масштабе 1 ед. = 2 м
        grass = grass_top(22, 13)
        trees = VGroup(*[tree_top(r, k).move_to(p) for r, k, p in [
            (0.8, "round", [-5.8, 2.4, 0]), (0.6, "pine", [-6.3, 0.6, 0]), (0.7, "round", [5.9, -2.2, 0]),
            (0.9, "pine", [6.2, 2.0, 0]), (0.5, "round", [-5.5, -2.6, 0])]])
        self.add(grass, trees)
        for i, t in enumerate(trees):     # кроны чуть «дышат» на ветру
            t.add_updater(lambda m, dt, i=i, st={"t": 0.0}: (st.__setitem__("t", st["t"] + dt),
                                                            m.scale(1 + 0.004 * np.sin(2 * PI * (0.4 * st["t"] + i / 5)))))
        self.camera.frame.set(width=11).move_to(ORIGIN)
        self.drift(0.01)
        bb = BatterBoards(W, H, offset=0.9, arm=1.1)
        corners = [np.array([sx * W / 2, sy * H / 2, 0]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        with self.beat("frame") as b:
            title = Plate("Шаг 1. Разметка", size=30).set_z_index(50)
            title.move_to(self.camera.frame.get_corner(UL) + RIGHT * 2.0 + DOWN * 0.6)
            self.pin(title)
            self.sfx("whoosh", gain_db=-3)
            self.play(FadeIn(title, shift=RIGHT * 0.3), run_time=0.4)
            # «нарисовать» дом на земле: карандаш обводит контур
            sketch = Polygon(*corners, stroke_color=P.PAPER, stroke_width=5)
            roof_sk = VGroup(Line(corners[3], [0, 0.6, 0]), Line(corners[2], [0, 0.6, 0])).set_stroke(P.PAPER, 3, opacity=0.6)
            pen = pencil(0.9).move_to(corners[0], aligned_edge=DL).shift(UP * 0.0)
            pen.shift(corners[0] - pen[2].get_center())
            self.add(pen)
            self.play(FadeIn(pen, shift=DOWN * 0.3), run_time=0.25)
            self.sfx("saw", gain_db=-14, dur=b.until("земле", end=True, minimum=0.6))
            draw_t = b.until("земле", end=True, minimum=0.6)

            def follow(m, a):
                pt = sketch.point_from_proportion(min(1, a))
                m.shift(pt - m[2].get_center())
            self.play(Create(sketch), UpdateFromAlphaFunc(pen, follow), run_time=draw_t, rate_func=linear)
            self.play(Create(roof_sk), FadeOut(pen, shift=UP * 0.4), run_time=0.4)
            self.at("Вокруг", lead=0.1)
            self.play(FadeOut(roof_sk), sketch.animate.set_stroke(opacity=0.35), self.cam_to(ORIGIN, 12.5, run_time=0.6), run_time=0.6)
            self.at("столбиков", lead=0.2)
            n = len(bb.posts)
            pt = b.until("досок", lead=0.1, minimum=0.5)
            for k in range(0, n, 3):
                self.sfx("hammer", delay=pt * k / n, gain_db=-3)
            self.play(LaggedStart(*[A.pop_in(p, run_time=0.25) for p in bb.posts], lag_ratio=0.1), run_time=pt)
            self.sfx("saw", gain_db=-6, dur=0.9)
            self.play(LaggedStart(*[Create(bd) for bd in bb.boards], lag_ratio=0.1), run_time=b.until("обноской", lead=0.4, minimum=0.6))
            self.play(self.punch(bb.boards[0].get_end(), 6.0), run_time=0.4)
            lbl = Callout("Обноска", bb.boards[0].get_end(), direction=DOWN + LEFT, length=0.8)
            self.sfx("pop")
            self.play(lbl.appear(run_time=b.rest(0.5)))
        with self.beat("strings") as b:
            strings = bb.strings()
            self.play(FadeOut(lbl), self.cam_to(ORIGIN, 15, run_time=b.until("натягивают", minimum=0.4)),
                      run_time=b.until("натягивают", minimum=0.4))
            st_t = b.until("шнуры", end=True, minimum=0.6) + 0.3
            for k in range(len(strings)):
                self.sfx("click", delay=st_t * k / len(strings))
            self.play(LaggedStart(*[Create(x) for x in strings], lag_ratio=0.25), run_time=st_t)
            dots = VGroup(*[Dot(p, radius=0.1, color=P.ACCENT) for p in corners])
            outline = Polygon(*corners, stroke_color=P.ACCENT, stroke_width=3, fill_color=P.PAPER, fill_opacity=0.12)
            self.play(self.punch(corners[2], 4.0), run_time=b.until("пересекаются", end=True, minimum=0.35))
            ring = Circle(radius=0.35, stroke_color=P.ACCENT, stroke_width=5).move_to(corners[2])
            tag = Plate("здесь угол дома", size=16).next_to(ring, DOWN, buff=0.1)
            self.at("углы", lead=0.15)
            self.sfx("pop")
            self.play(GrowFromCenter(dots[2]), Create(ring), FadeIn(tag), run_time=0.4)
            self.play(self.cam_to(ORIGIN, 15, run_time=0.6), FadeOut(ring), FadeOut(tag), run_time=0.6)
            self.sfx("pop", gain_db=-3)
            self.play(LaggedStart(*[GrowFromCenter(dots[i]) for i in (0, 1, 3)], lag_ratio=0.2), Create(outline), FadeOut(sketch),
                      run_time=b.rest(0.4))
        with self.beat("diagonals") as b:
            hint = Plate("Хитрость!", size=30, color=P.ACCENT).move_to([0, 0, 0])
            self.sfx("pop")
            self.play(A.pop_in(hint), run_time=0.4)
            d1 = Line(corners[0], corners[2], stroke_color=P.ACCENT, stroke_width=5)
            d2 = Line(corners[1], corners[3], stroke_color=P.COLD, stroke_width=5)
            q = Plate("Угол прямой?", size=30).next_to(outline, DOWN, buff=0.6)
            self.at("проверить", lead=0.2)
            self.play(FadeOut(hint), A.pop_in(q), *[Indicate(dt, color=P.ACCENT, scale_factor=1.8) for dt in dots], run_time=0.6)
            # «без всяких приборов»: угольник перечёркивается
            sq = VGroup(Polygon([0, 0, 0], [1.4, 0, 0], [1.4, 0.3, 0], [0.3, 0.3, 0], [0.3, 1.4, 0], [0, 1.4, 0],
                                fill_color=c("#FFD23F"), fill_opacity=1, stroke_color=P.INK, stroke_width=2),
                        *[Line([0.3 + 0.2 * k, 0, 0], [0.3 + 0.2 * k, 0.12, 0], stroke_color=P.INK, stroke_width=1.5) for k in range(5)]
                        ).move_to([0, 0.2, 0])
            self.at("приборов", lead=0.35)
            self.sfx("pop")
            self.play(A.pop_in(sq), run_time=0.3)
            no = Cross(sq, stroke_color=P.BAD, stroke_width=7, scale_factor=0.9)
            self.sfx("buzz", gain_db=-5)
            self.play(Create(no), run_time=0.3)
            self.play(FadeOut(VGroup(sq, no), scale=0.6), run_time=b.until("измерить", lead=0.1, minimum=0.3))
            # рулетка: тянем первую диагональ
            self.at("измерить", lead=0.1)
            self.sfx("click")
            self.play(Create(d1), run_time=b.until("диагонали", end=True, minimum=0.5))
            t1 = Plate("12,8 м", size=26, color=P.ACCENT).move_to(d1.point_from_proportion(0.3) + UP * 0.35 + LEFT * 0.3)
            self.sfx("click")
            self.play(Create(d2), A.pop_in(t1), run_time=0.6)
            t2 = Plate("12,8 м", size=26, color=P.COLD).move_to(d2.point_from_proportion(0.3) + UP * 0.35 + RIGHT * 0.3)
            self.play(A.pop_in(t2), run_time=0.35)
            self.at("одинаковые", lead=0.2)
            self.play(self.punch(VGroup(t1, t2), 6.0), Indicate(t1, scale_factor=1.15), Indicate(t2, scale_factor=1.15), run_time=0.6)
            ok = Plate("Диагонали равны = углы прямые", size=30, color=P.INK).next_to(outline, DOWN, buff=0.6)
            self.at("прямоугольник", lead=0.2)
            self.sfx("ding")
            self.play(FadeOut(q), self.cam_to(ORIGIN, 15, run_time=0.5), FadeIn(ok, shift=UP * 0.2),
                      outline.animate.set_fill(P.OK, 0.35), run_time=0.5)
            self.play(outline.animate.set_fill(P.PAPER, 0.12), run_time=b.rest(0.3))
        with self.beat("error") as b:
            skew = [corners[0], corners[1], corners[2] + RIGHT * 0.45, corners[3] + RIGHT * 0.45]
            bad = Polygon(*skew, stroke_color=P.BAD, stroke_width=4)
            bd1, bd2 = Line(skew[0], skew[2], stroke_color=P.BAD, stroke_width=4), Line(skew[1], skew[3], stroke_color=P.BAD, stroke_width=4)
            l1 = Plate("13,1 м", size=24, color=P.BAD).move_to(t1)
            l2 = Plate("12,5 м", size=24, color=P.BAD).move_to(t2)
            self.sfx("buzz")
            self.play(Transform(outline, bad), Transform(d1, bd1), Transform(d2, bd2), Transform(t1, l1), Transform(t2, l2),
                      FadeOut(ok), *[dt.animate.move_to(p) for dt, p in zip(dots, skew)], run_time=b.until("сантиметров", end=True, minimum=0.6))
            # к чему это приводит: кривая коробка, крыша не садится
            panel = RoundedRectangle(width=5.2, height=4.2, corner_radius=0.2, fill_color=P.SKY_BOTTOM, fill_opacity=1,
                                     stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([0, 0, 0])
            gnd = Rectangle(width=5.2, height=0.5, fill_color=P.GRASS, fill_opacity=1, stroke_width=0).move_to([0, -1.85, 0])
            good_box = Polygon([-1.4, -1.6, 0], [1.4, -1.6, 0], [1.4, 0.6, 0], [-1.4, 0.6, 0], fill_color=P.PLASTER, fill_opacity=1,
                               stroke_color=P.INK, stroke_width=S.OUTLINE)
            box = Polygon([-1.4, -1.6, 0], [1.4, -1.6, 0], [1.75, 0.6, 0], [-1.05, 0.6, 0], fill_color=P.PLASTER, fill_opacity=1,
                          stroke_color=P.INK, stroke_width=S.OUTLINE)
            roof = Polygon([-1.9, 0.6, 0], [1.9, 0.6, 0], [0, 1.7, 0], fill_color=P.ROOF, fill_opacity=1, stroke_color=P.INK,
                           stroke_width=S.OUTLINE).shift(UP * 2.4)
            self.at("превратится", lead=0.3)
            self.sfx("whoosh")
            self.play(FadeIn(VGroup(panel, gnd), scale=0.8), FadeIn(good_box), run_time=0.4)
            self.at("кривые", lead=0.1)
            self.sfx("crack")
            self.play(Transform(good_box, box), run_time=0.45)
            self.at("крышу", lead=0.2)
            self.play(roof.animate.shift(DOWN * 1.5), run_time=0.45, rate_func=rate_functions.ease_in_quad)
            self.sfx("thud")
            self.play(roof.animate.shift(DOWN * 0.3 + RIGHT * 0.25).rotate(-0.2), fx.shake(self, 0.05, 0.3), run_time=0.3)
            gap = Plate("не встаёт!", size=24, color=P.BAD).move_to([1.6, 1.6, 0])
            self.at("встанет", lead=0.2)
            self.sfx("buzz", gain_db=-4)
            self.play(A.pop_in(gap), Wiggle(roof), run_time=0.6)
            warn = Plate("Кривой угол — кривой дом", size=30, color=P.BAD).move_to([0, -2.6, 0])
            self.play(FadeIn(warn, shift=UP * 0.2), run_time=b.rest(0.6))


def roots(x0, x1, y_top, depth=0.35, n=14, seed=2):
    """Корни растений в плодородном слое."""
    rng = np.random.default_rng(seed)
    g = VGroup()
    for x in np.linspace(x0, x1, n):
        x += rng.uniform(-0.15, 0.15)
        pts = [np.array([x, y_top, 0])]
        for k in range(3):
            pts.append(pts[-1] + np.array([rng.uniform(-0.12, 0.12), -depth / 3 * rng.uniform(0.7, 1.1), 0]))
        r = VMobject(stroke_color=c("#E9D8A6"), stroke_width=2).set_points_smoothly(pts)
        g.add(r)
    return g


def found_icon(kind, w=1.1):
    """Значок типа фундамента: strip — лента, slab — плита, piles — сваи."""
    house = Polygon([-w / 2, 0.15, 0], [w / 2, 0.15, 0], [w / 2, 0.7, 0], [0, 1.0, 0], [-w / 2, 0.7, 0],
                    fill_color=P.PLASTER, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5)
    ink = dict(fill_color=P.CONCRETE, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5)
    if kind == "strip":
        base = VGroup(Rectangle(width=0.14, height=0.55, **ink).move_to([-w / 2 + 0.07, -0.12, 0]),
                      Rectangle(width=0.14, height=0.55, **ink).move_to([w / 2 - 0.07, -0.12, 0]))
    elif kind == "slab":
        base = Rectangle(width=w + 0.1, height=0.16, **ink).move_to([0, 0.07, 0])
    else:
        base = VGroup(*[Rectangle(width=0.09, height=1.0, **ink).move_to([x, -0.35, 0]) for x in np.linspace(-w / 2 + 0.1, w / 2 - 0.1, 4)])
    return VGroup(base, house)


class S03Prepare(StudioScene):
    """Изыскания и снятие плодородного слоя — с инженером, буровой и бульдозером."""

    def construct(self):
        d = site(0)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.camera.frame.set(width=11).move_to([-1.0, 0.0, 0])
        self.drift(0.01)
        eng = Person(1.0, "engineer", tool="plan").move_to([-7.5, SURFACE, 0], aligned_edge=DOWN)
        self.add(eng)
        with self.beat("survey") as b:
            self.play(eng.walk_to(-2.6, run_time=b.until("знать", minimum=1.0)), run_time=b.until("знать", minimum=1.0))
            self.play(eng.gesture("think", 0.8), run_time=0.8)
            self.at("ногами", lead=0.3)
            qs = VGroup(*[Text("?", font=FONT, weight="BOLD", font_size=46, color=P.PAPER).move_to([x, y, 0])
                          for x, y in ((-3.3, -2.0), (-2.5, -2.7), (-1.7, -1.9))])
            self.sfx("pop"); self.sfx("pop", delay=0.15); self.sfx("pop", delay=0.3)
            self.play(self.cam_to([-2.2, -1.4, 0], 8.0, run_time=0.5), LaggedStart(*[A.pop_in(q) for q in qs], lag_ratio=0.3), run_time=0.7)
            # буровая въезжает на слове «бурят»
            rig = DrillRig(0.65).move_to([-10, SURFACE, 0], aligned_edge=DOWN)
            self.add(rig)
            fx.smoke(self, lambda: rig[5].get_top() + UP * 0.1, every=0.3)
            self.at("бурят", lead=0.9)
            self.sfx("engine", gain_db=-6, dur=2.0)
            self.play(FadeOut(qs), eng.walk_to(-4.6, run_time=0.9), rig.animate.move_to([-1.6, SURFACE, 0], aligned_edge=DOWN),
                      self.cam_to([-1.2, -1.2, 0], 9.5, run_time=0.9), run_time=0.9, rate_func=rate_functions.ease_out_cubic)
            bx = rig.get_right()[0] - 0.33
            depth = SURFACE - 3.0
            bit = Line([bx, SURFACE + 0.3, 0], [bx, SURFACE + 0.29, 0], stroke_color=P.INK, stroke_width=6)
            spiral = DashedLine([bx, SURFACE + 0.3, 0], [bx, SURFACE + 0.29, 0], stroke_color=P.METAL, stroke_width=8, dash_length=0.08)
            self.add(bit, spiral)
            drill_t = b.until("образцы", lead=0.3, minimum=0.8)
            self.sfx("drill", gain_db=-4, dur=drill_t)
            self.play(bit.animate.put_start_and_end_on([bx, SURFACE + 0.3, 0], [bx, depth, 0]),
                      UpdateFromAlphaFunc(spiral, lambda m, a: m.become(DashedLine([bx, SURFACE + 0.3, 0], [bx, SURFACE + 0.3 - (SURFACE + 0.3 - depth) * a, 0],
                                                                                 stroke_color=P.METAL, stroke_width=8, dash_length=0.08)
                                                                      .shift(DOWN * 0.04 * np.sin(a * 60)))),
                      fx.dust([bx, SURFACE, 0], P.LOAM, n=10, spread=0.6, run_time=drill_t),
                      self.cam_to([0.0, -2.2, 0], 9.0, run_time=drill_t), run_time=drill_t)
            # образец поднимается из скважины
            col = soil_column([(P.TOPSOIL, 0.4), (P.LOAM, 0.9), (P.CLAY, 1.0), (P.SAND, 0.7)], width=0.45)
            col.move_to([bx + 1.7, -2.3, 0])
            frame_ = SurroundingRectangle(col, color=P.INK, buff=0.08, corner_radius=0.05)
            tag = Plate("Образец грунта", size=22).next_to(frame_, UP, buff=0.12)
            self.sfx("whoosh")
            self.play(FadeOut(VGroup(bit, spiral)), FadeIn(col, shift=UP * 1.0), Create(frame_), run_time=0.5)
            self.sfx("pop")
            self.play(A.pop_in(tag), self.punch(col, 6.0), run_time=b.rest(0.4))
        with self.beat("depends") as b:
            cols = VGroup(
                VGroup(soil_column([(P.SAND, 1.0)], 0.5), label("песок", 22)),
                VGroup(soil_column([(P.CLAY, 1.0)], 0.5), label("глина", 22)),
                VGroup(soil_column([(c("#5B4A3A"), 0.35), (P.GROUNDWATER, 0.65)], 0.5), label("болото", 22)),
            )
            for k in cols:
                k[1].next_to(k[0], DOWN, buff=0.12)
            cols.arrange(RIGHT, buff=1.1).move_to([4.6, -2.75, 0])
            icons = VGroup(found_icon("strip"), found_icon("slab"), found_icon("piles"))
            for ic, k in zip(icons, cols):
                ic.scale(0.62).next_to(k[0], UP, buff=0.55)
            names = VGroup(*[label(t, 20, color=P.INK_SOFT) for t in ("ленточный", "плита", "сваи")])
            for nm, ic in zip(names, icons):
                nm.next_to(ic, UP, buff=0.1)
            panel = RoundedRectangle(width=cols.width + 1.0, height=4.4, corner_radius=0.18, fill_color=P.PAPER, fill_opacity=0.96,
                                     stroke_color=P.INK, stroke_width=S.OUTLINE_THIN).move_to([4.6, -1.65, 0])
            head = label("Грунт → фундамент", 24).move_to(panel.get_top() + DOWN * 0.3)
            self.sfx("whoosh")
            self.play(FadeOut(VGroup(col, frame_, tag)), self.cam_to([3.0, -1.5, 0], 9.0, run_time=0.5), FadeIn(panel, shift=LEFT * 0.5),
                      FadeIn(head), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in cols], lag_ratio=0.25), run_time=b.until("вода", lead=0.2, minimum=0.6))
            wl = cols[2][0][1]
            self.sfx("water", gain_db=-8, dur=1.2)
            self.play(Indicate(wl, color=P.WATER, scale_factor=1.15), run_time=0.6)
            self.at("фундамент", lead=0.3)
            self.play(LaggedStart(*[GrowFromEdge(ic, DOWN) for ic in icons], lag_ratio=0.15), run_time=0.6)
            for i, w in enumerate(("песка", "глины", "болотистой")):
                self.at(w, lead=0.15)
                self.sfx("pop")
                self.play(Circumscribe(VGroup(cols[i], icons[i]), color=P.ACCENT, run_time=0.5), FadeIn(names[i], shift=DOWN * 0.1), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.3))
        with self.beat("topsoil") as b:
            self.play(FadeOut(VGroup(panel, cols, icons, names, head)), rig.animate.shift(LEFT * 9), eng.animate.shift(LEFT * 5),
                      self.cam_to([0.8, -0.4, 0], 12.5, run_time=0.6), run_time=0.6)
            self.remove(rig)
            doz = Bulldozer(0.62).move_to([-8.5, SURFACE + 0.02, 0], aligned_edge=DOWN)
            self.add(doz)
            fx.smoke(self, lambda: doz[3].get_top() + UP * 0.05, every=0.25)
            self.sfx("engine", gain_db=-5, dur=b.duration + 1.0)
            self.play(doz.animate.move_to([-5.6, SURFACE + 0.02, 0], aligned_edge=DOWN), run_time=b.until("снимают", minimum=0.5))
            strip = strip_rect().stretch(0.001, 0, about_edge=LEFT)
            target_strip = strip_rect()
            pile = soil_pile(2.0, 0.9).move_to([PILE_X, SURFACE + 0.12, 0], aligned_edge=DOWN)
            self.add(strip, doz)
            pile.save_state(); pile.stretch(0.05, 1, about_edge=DOWN).stretch(0.3, 0, about_edge=DOWN)
            self.add(pile)
            push_t = b.until("корнями", lead=0.4, minimum=1.0)

            def push(m, a):
                m.become(target_strip.copy().stretch(max(a, 0.001), 0, about_edge=LEFT))
            self.sfx("dig", gain_db=-2)
            self.play(UpdateFromAlphaFunc(strip, push), doz.animate.move_to([PILE_X - 1.9, SURFACE - TOPSOIL_H + 0.02, 0], aligned_edge=DOWN),
                      Restore(pile), fx.dust([PILE_X - 1.2, SURFACE + 0.2, 0], P.TOPSOIL, n=12, spread=1.2, run_time=push_t),
                      run_time=push_t, rate_func=linear)
            self.sfx("dump")
            # крупно: корни в снятой земле
            rts = roots(PILE_X - 0.8, PILE_X + 0.8, SURFACE + 0.6, 0.5, n=8)
            self.play(self.punch(pile.get_center() + UP * 0.3, 5.5), Create(rts), run_time=0.5)
            tag = Plate("земля с корнями", size=20).next_to(pile, UP, buff=0.12)
            self.play(A.pop_in(tag), run_time=0.4)
            # вставка: дом на мягкой земле проседает — на слове «просела»
            self.at("домом", lead=0.3)
            box = RoundedRectangle(width=2.6, height=1.9, corner_radius=0.15, fill_color=P.SKY_BOTTOM, fill_opacity=1,
                                   stroke_color=P.INK, stroke_width=S.OUTLINE).move_to(self.camera.frame.get_center() + LEFT * 0.0 + UP * 0.1)
            soft = Rectangle(width=2.6, height=0.6, fill_color=P.TOPSOIL, fill_opacity=1, stroke_width=0).move_to(box.get_bottom() + UP * 0.4)
            mini = found_icon("slab", 1.2).scale(0.6).move_to(soft.get_top() + UP * 0.33)
            self.play(FadeIn(VGroup(box, soft, mini), scale=0.85), FadeOut(tag), run_time=0.35)
            self.at("просела", lead=0.1)
            self.sfx("crack")
            self.play(mini.animate.shift(DOWN * 0.3).rotate(-0.12), soft.animate.stretch(0.85, 1, about_edge=DOWN), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.3))
        with self.beat("pile") as b:
            self.play(FadeOut(VGroup(box, soft, mini, rts)), self.cam_to([3.0, -0.2, 0], 9.5, run_time=0.5), doz.animate.shift(LEFT * 1.6),
                      run_time=0.5)
            bob = Person(1.0, "builder", tool="shovel", facing=-1).move_to([8.5, SURFACE, 0], aligned_edge=DOWN)
            self.add(bob)
            self.play(bob.walk_to(PILE_X + 1.6, run_time=b.until("Запомните", minimum=0.6)), run_time=b.until("Запомните", minimum=0.6))
            ring = Circle(radius=1.15, stroke_color=P.ACCENT, stroke_width=5).move_to(pile.get_center() + UP * 0.1)
            self.sfx("pop")
            self.play(Create(ring), bob.gesture("point", 1.0), self.punch(pile.get_center() + UP * 0.4, 7.5), run_time=0.7)
            self.at("пригодится", lead=0.3)
            note = Plate("Ещё пригодится!", size=28).next_to(pile, UP, buff=0.55)
            self.sfx("ding")
            self.play(FadeIn(note, shift=DOWN * 0.2), pile.animate.scale(1.06), bob.gesture("nod", 0.6), rate_func=there_and_back, run_time=0.6)
            self.add(note)
            self.play(Wait(), run_time=b.rest(0.3))


class S04Earthworks(StudioScene):
    """Разрез грунта, пучение, выбор плиты, экскаватор и смена дней."""

    def construct(self):
        d = site(3)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        ground = d["ground"]
        self.camera.frame.set(width=11).move_to([1.0, 0.0, 0])
        with self.beat("layers") as b:
            self.sfx("swoosh_down")
            self.play(self.cam_to([0, -2.3, 0], width=11, run_time=b.until("разрез", lead=0.3, minimum=0.8)),
                      run_time=b.until("разрез", lead=0.3, minimum=0.8))
            # «нож» разреза проходит сверху вниз
            knife = Line([-6, SURFACE + 0.4, 0], [6, SURFACE + 0.4, 0], stroke_color=P.PAPER, stroke_width=6)
            self.sfx("whoosh")
            self.play(knife.animate.shift(DOWN * 4.6), run_time=0.5, rate_func=rate_functions.ease_in_out_sine)
            self.remove(knife)
            self.drift(0.008)
            names = [n for n, *_ in SOIL]
            labels = {}
            for name, w in zip(names, ("почва", "суглинок", "глина", "песок")):
                y = ground.layers[name][0].get_center()[1]
                if name == "Почва":
                    y = SURFACE - 0.2
                if name == "Песок":
                    y = ground.layers[name][0].get_top()[1] - 0.5
                labels[name] = Plate(name, size=24).move_to([-3.8, y, 0])
                self.at(w, lead=0.15)
                self.sfx("pop")
                self.play(FadeIn(labels[name], shift=RIGHT * 0.3), Indicate(ground.layers[name][0], color=P.PAPER, scale_factor=1.0),
                          run_time=0.35)
            self.play(Wait(), run_time=b.rest(0.2))
        with self.beat("behave") as b:
            clay, sand = ground.layers["Глина"][0], ground.layers["Песок"][0]
            weight = VGroup(Rectangle(width=1.1, height=0.55, fill_color=P.METAL, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE),
                            Text("тонна", font=FONT, font_size=20, color=P.INK))
            self.at("тяжестью", lead=0.4)
            self.drift(0)
            weight.move_to([2.4, STRIP_Y + 2.0, 0])
            self.add(weight)
            self.play(weight.animate.move_to([2.4, STRIP_Y + 0.28, 0]), run_time=0.4, rate_func=rate_functions.ease_in_quad)
            self.sfx("thud")
            self.play(fx.shake(self, 0.04, 0.3), fx.dust([2.4, STRIP_Y, 0], P.LOAM, n=8, spread=0.7), run_time=0.4)
            self.at("Одни", lead=0.2)
            ok = Plate("песок почти не сжимается", size=22, color=P.OK).move_to([1.6, sand.get_top()[1] - 0.6, 0])
            self.play(Circumscribe(sand, color=P.OK, run_time=0.6), FadeIn(ok), run_time=0.6)
            self.at("воду", lead=0.6)
            drops = VGroup(*[Dot(radius=0.06, color=P.WATER).move_to([x, clay.get_center()[1] + np.sin(x * 3) * 0.25, 0])
                             for x in np.linspace(-3, 3.5, 14)])
            self.sfx("water", gain_db=-8, dur=1.0)
            self.play(FadeOut(ok), LaggedStart(*[FadeIn(dp, shift=DOWN * 0.3) for dp in drops], lag_ratio=0.06), run_time=0.7)
            self.at("замерзая", lead=0.2)
            frost = Plate("−15°", size=26, color=P.COLD).move_to([-1.4, STRIP_Y + 1.1, 0])
            crystals = VGroup(*[Star(n=6, outer_radius=0.1, inner_radius=0.04, color=P.COLD, fill_opacity=1).move_to(dp) for dp in drops])
            self.sfx("wind", gain_db=-6, dur=1.5)
            self.play(FadeIn(frost), ReplacementTransform(drops, crystals), clay.animate.set_fill(c("#9DB4C0")), run_time=0.5)
            self.at("расширяются", lead=0.15)
            ups = VGroup(*[Arrow([x, clay.get_top()[1] - 0.2, 0], [x, STRIP_Y - 0.05, 0], buff=0, color=P.COLD, stroke_width=5)
                           for x in (2.05, 2.4, 2.75)])
            self.play(crystals.animate.scale(1.35), clay.animate.stretch(1.12, 1), run_time=0.45)
            self.at("приподнять", lead=0.15)
            self.sfx("crack")
            self.play(GrowArrow(ups[0]), GrowArrow(ups[1]), GrowArrow(ups[2]), weight.animate.shift(UP * 0.25).rotate(0.08), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.3))
            self.play(FadeOut(VGroup(crystals, frost, weight, ups)), clay.animate.set_fill(P.CLAY).stretch(1 / 1.12, 1),
                      *[FadeOut(l) for l in labels.values()], run_time=0.4)
        with self.beat("choice") as b:
            ghost = DashedVMobject(Rectangle(width=SPEC.width + 0.2, height=SPEC.found_h + SPEC.cushion_h, stroke_color=P.ACCENT,
                                             stroke_width=4).move_to([0, PIT_BOTTOM + (SPEC.found_h + SPEC.cushion_h) / 2, 0]), num_dashes=40)
            ghost_house = DashedVMobject(Polygon([-SPEC.width / 2, SURFACE, 0], [SPEC.width / 2, SURFACE, 0], [SPEC.width / 2, SURFACE + 2.3, 0],
                                                 [0, SURFACE + 3.6, 0], [-SPEC.width / 2, SURFACE + 2.3, 0], stroke_color=P.PAPER, stroke_width=3),
                                         num_dashes=50)
            t = Plate("Фундамент-плита", size=30).move_to([0, 2.0, 0])
            self.play(self.cam_to([0, -0.4, 0], 11, run_time=b.until("плиту", lead=0.3, minimum=0.5)), run_time=b.until("плиту", lead=0.3, minimum=0.5))
            self.sfx("pop")
            self.play(FadeIn(t, shift=DOWN * 0.2), Create(ghost), run_time=0.5)
            self.at("всем", lead=0.2)
            self.play(Create(ghost_house), ghost.animate.set_fill(P.CONCRETE, 0.5), run_time=0.7)
            self.at("неглубокий", lead=0.15)
            dep = Dimension([SPEC.width / 2 + 0.6, STRIP_Y, 0], [SPEC.width / 2 + 0.6, PIT_BOTTOM, 0], "≈0,6 м", offset=0.3)
            self.play(self.punch([2.5, PIT_BOTTOM + 0.4, 0], 6.0), FadeIn(dep), run_time=0.5)
            self.at("широкий", lead=0.15)
            dim = Dimension([-PIT_W / 2, PIT_BOTTOM - 0.05, 0], [PIT_W / 2, PIT_BOTTOM - 0.05, 0], "широкий котлован", offset=-0.35)
            self.play(self.cam_to([0, -0.8, 0], 11, run_time=0.5), FadeIn(dim), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.3))
        with self.beat("dig") as b:
            exc = Excavator(scale=0.62).move_to([-10, SURFACE + 0.02, 0], aligned_edge=DOWN)
            self.add(exc)
            fx.smoke(self, lambda: exc.cabin[0].get_top() + UP * 0.05, every=0.25)
            self.sfx("engine", gain_db=-4, dur=b.duration)
            arrive = b.until("экскаватор", end=True, minimum=0.8)
            self.play(FadeOut(VGroup(t, dim, dep, ghost_house)), self.cam_to([-0.8, -0.5, 0], width=12.5, run_time=arrive),
                      exc.animate.move_to([-4.3, SURFACE + 0.02, 0], aligned_edge=DOWN), run_time=arrive)
            pit = pit_rect()
            self.add(ghost)
            pile2 = soil_pile(1.6, 0.6, P.LOAM).move_to([-7.0, SURFACE + 0.02, 0], aligned_edge=DOWN)
            pile2.save_state(); pile2.stretch(0.05, 1, about_edge=DOWN).stretch(0.3, 0, about_edge=DOWN)
            self.add(pile2)
            cyc = max(0.9, b.until("дней", lead=0.3, minimum=1.8) / 2)
            for k in range(2):
                self.play(exc.pose(boom=-26, stick=22, bucket=15), run_time=cyc * 0.3)
                self.sfx("dig")
                self.play(exc.pose(bucket=-70), A.remove_soil(pit) if k == 0 else Wait(), fx.dust(exc.bucket_tip(), P.LOAM, n=8, spread=0.7),
                          run_time=cyc * 0.35)
                self.play(exc.pose(boom=10, stick=25, bucket=-80), run_time=cyc * 0.2)
                self.sfx("dump", gain_db=-3)
                self.play(Restore(pile2) if k == 0 else pile2.animate.scale(1.12, about_edge=DOWN), run_time=cyc * 0.15)
            # «через пару дней»: сутки пролетают
            night = Rectangle(width=60, height=40, fill_color=c("#1D2440"), fill_opacity=0, stroke_width=0).set_z_index(40)
            self.add(night)
            day = Plate("День 1", size=28, color=P.INK).set_z_index(50)
            day.move_to(self.camera.frame.get_corner(UR) + LEFT * 1.4 + DOWN * 0.6)
            self.add(day)
            for k in (2, 3):
                self.play(night.animate.set_fill(opacity=0.55), run_time=0.3)
                day.become(Plate(f"День {k}", size=28, color=P.INK).set_z_index(50).move_to(day))
                self.sfx("tick")
                self.play(night.animate.set_fill(opacity=0), run_time=0.3)
            self.play(exc.pose(boom=0, stick=0, bucket=0), FadeOut(ghost), run_time=0.4)
            self.at("яма", lead=0.2)
            done = Plate("Котлован готов", size=30, color=P.OK).move_to([0, 1.2, 0])
            self.sfx("ding")
            self.play(A.pop_in(done), Circumscribe(pit, color=P.OK), run_time=0.6)
            self.play(exc.animate.shift(LEFT * 5), FadeOut(day), run_time=b.rest(0.5))


class S05Base(StudioScene):
    """Подушка: геотекстиль, слои песка и щебня, виброплита, зачем трамбовать."""

    def construct(self):
        d = site(4)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "intro": [("подушку", "point", "pop")],
            "geotextile": [("стелют", "explain", "whoosh"), ("смешиваться", "no", None)],
            "layers": [("песок", "point", "dump"), ("слоями", "explain", None), ("виброплитой", "point", "vibro"), ("плотно", "thumb", "ding")],
            "why": [("стараний", "shrug", None), ("трещины", "surprise", "crack")],
        }
        self.host = host(self, -3.5, 4, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=7).move_to([-0.6, PIT_BOTTOM + 0.7, 0])
        with self.beat("intro") as b:
            t = Plate("Подушка", size=30).move_to([-0.6, PIT_BOTTOM + 1.5, 0])
            self.play(FadeIn(t, shift=DOWN * 0.2), run_time=b.share(0.3))
            self.play(Circumscribe(d["pit"], color=P.ACCENT, buff=0.05), run_time=b.rest(0.5))
        with self.beat("geotextile") as b:
            geo = geotextile()
            self.play(FadeOut(t), Create(geo), run_time=b.share(0.4))
            cg = Callout("Геотекстиль", geo.point_from_proportion(0.42), direction=DOWN + RIGHT, length=0.45, size=20)
            self.play(cg.appear(run_time=b.rest(0.6)))
        with self.beat("layers") as b:
            h = SPEC.cushion_h
            x0 = -PIT_W / 2 + 0.02
            plate = VibroPlate(0.6).move_to([x0 + 0.4, PIT_BOTTOM, 0], aligned_edge=DOWN)
            layers_ = VGroup()
            specs = [(P.SAND, "песок"), (P.GRAVEL, "щебень")]
            self.play(FadeOut(cg), run_time=b.share(0.05))
            for i, (col, name) in enumerate(specs):
                lay = Rectangle(width=PIT_W - 0.04, height=h / 2 + 0.02, fill_color=col, fill_opacity=1, stroke_color=P.INK,
                                stroke_width=S.OUTLINE_THIN).move_to([0, PIT_BOTTOM + h / 4 + i * h / 2, 0])
                loose = lay.copy().stretch(1.6, 1, about_edge=DOWN)
                self.play(A.pour(loose), run_time=b.share(0.12))
                if i == 0:
                    plate.move_to([x0 + 0.4, loose.get_top()[1], 0], aligned_edge=DOWN)
                    self.play(FadeIn(plate), run_time=b.share(0.04))
                plate.move_to([x0 + 0.4, loose.get_top()[1], 0], aligned_edge=DOWN)
                shake = lambda m, dt: m.shift(UP * 0.012 * np.sin(self.renderer.time * 90))
                plate.add_updater(shake)
                self.play(plate.animate.move_to([PIT_W / 2 - 0.5, lay.get_top()[1], 0], aligned_edge=DOWN),
                          Transform(loose, lay), run_time=b.share(0.2), rate_func=linear)
                plate.clear_updaters()
                layers_.add(loose)
                tag = Plate(f"{name}: слой 15–20 см", size=18).move_to([-1.6 + i * 2.6, PIT_BOTTOM + 0.95 + i * 0.4, 0])
                tag.add(Line(tag.get_bottom(), [tag.get_center()[0], lay.get_center()[1], 0], stroke_color=P.INK, stroke_width=2))
                self.add(tag)
                layers_.add(tag)
            self.play(FadeOut(plate), run_time=b.rest(0.3))
        with self.beat("why") as b:
            # сравнение: плотная и рыхлая подушка под нагрузкой
            self.play(FadeOut(layers_[1]), FadeOut(layers_[3]), self.cam_to([0, 6.0, 0], width=10, run_time=b.share(0.2)), run_time=b.share(0.2))
            panel = Rectangle(width=10.5, height=6, fill_color=P.PAPER, fill_opacity=1, stroke_width=0).move_to([0, 6, 0])
            self.add(panel)
            rng = np.random.default_rng(4)

            def column(cx, dense):
                g = VGroup()
                for i in range(60):
                    x = cx + rng.uniform(-1.3, 1.3)
                    y = 4.2 + rng.uniform(0, 1.6 if dense else 2.4)
                    g.add(Circle(radius=0.11, fill_color=P.SAND, fill_opacity=1, stroke_color=P.INK, stroke_width=1).move_to([x, y, 0]))
                return g
            dense, loose = column(-2.5, True), column(2.5, False)
            wl = Rectangle(width=2.6, height=0.9, fill_color=P.AERATED, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([-2.5, 6.3, 0])
            wr = wl.copy().move_to([2.5, 7.1, 0])
            tl = Plate("утрамбовано", size=24, color=P.OK).move_to([-2.5, 3.6, 0])
            tr = Plate("рыхло", size=24, color=P.BAD).move_to([2.5, 3.6, 0])
            self.play(FadeIn(dense), FadeIn(loose), FadeIn(wl), FadeIn(wr), FadeIn(tl), FadeIn(tr), run_time=b.share(0.2))
            crack = VMobject(stroke_color=P.BAD, stroke_width=4).set_points_as_corners([[2.3, 6.95, 0], [2.45, 6.65, 0], [2.35, 6.45, 0], [2.55, 6.2, 0]])
            self.play(loose.animate.stretch(0.65, 1, about_edge=DOWN), wr.animate.shift(DOWN * 0.85).rotate(-0.08), run_time=b.share(0.3))
            crack.move_to(wr.get_center())
            self.play(Create(crack), Wiggle(wr), run_time=b.rest(0.3))


class S06Foundation(StudioScene):
    """Опалубка, арматура, бетон и почему плита держит дом."""

    def construct(self):
        d = site(5)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "formwork": [("главное", "explain", "whoosh"), ("опалубку", "point", "hammer")],
            "rebar": [("каркас", "point", "click"), ("железо", "think", None), ("трескается", "surprise", "crack"), ("команда", "thumb", "ding")],
            "pour": [("бетономешалка", "point", None), ("цельной", "thumb", None)],
            "cure": [("высыхает", "no", None), ("каменеет", "explain", None), ("четыре", "point", "tick")],
            "skis": [("проваливается", "think", None), ("лыжах", "point", "whoosh"), ("тонет", "surprise", None), ("грунту", "thumb", "ding")],
        }
        self.host = host(self, -3.7, 5, facing=1)
        self.drift(0.006)
        house = d["house"]
        f = house.foundation
        self.camera.frame.set(width=9).move_to([0, -1.0, 0])
        with self.beat("formwork") as b:
            fw = formwork(f.get_left()[0], f.get_right()[0], f.get_bottom()[1], SPEC.found_h)
            self.play(LaggedStart(*[A.drop_in(p, 0.6) for p in fw], lag_ratio=0.4), run_time=b.share(0.5))
            cf = Callout("Опалубка", fw[1].get_top(), direction=UP + LEFT, length=0.6, size=22)
            self.play(cf.appear(run_time=b.rest(0.6)))
        with self.beat("rebar") as b:
            mesh = rebar_mesh(f.get_left()[0] + 0.1, f.get_right()[0] - 0.1, f.get_bottom()[1] + 0.12, f.get_top()[1] - 0.12)
            self.play(FadeOut(cf), Create(mesh), run_time=b.share(0.15))
            # демонстрация: балка без арматуры и с арматурой
            self.play(self.cam_to([0, 6, 0], width=10, run_time=b.share(0.1)))
            panel = Rectangle(width=11, height=6, fill_color=P.PAPER, fill_opacity=1, stroke_width=0).move_to([0, 6, 0])
            self.add(panel)

            def beam_demo(cx, rebar):
                beam = Rectangle(width=3.6, height=0.45, fill_color=P.CONCRETE, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE)
                beam.insert_n_curves(40).move_to([cx, 6.0, 0])
                sup = VGroup(*[Triangle(fill_color=P.INK_SOFT, fill_opacity=1, stroke_width=0).scale(0.18).move_to([cx + s * 1.6, 5.62, 0]) for s in (-1, 1)])
                g = VGroup(beam, sup)
                bar = None
                if rebar:
                    bar = Line([cx - 1.7, 5.86, 0], [cx + 1.7, 5.86, 0], stroke_color=P.REBAR, stroke_width=5)
                    g.add(bar)
                return g, beam, bar
            g1, b1, _ = beam_demo(-2.8, False)
            g2, b2, bar = beam_demo(2.8, True)
            t1 = label("только бетон", 24).next_to(g1, DOWN, buff=0.5)
            t2 = label("бетон + арматура", 24).next_to(g2, DOWN, buff=0.5)
            self.play(FadeIn(g1), FadeIn(g2), FadeIn(t1), FadeIn(t2), run_time=b.share(0.1))
            loads = VGroup(*[Arrow([cx, 7.4, 0], [cx, 6.3, 0], buff=0, color=P.ACCENT, stroke_width=7) for cx in (-2.8, 2.8)])
            self.play(GrowArrow(loads[0]), GrowArrow(loads[1]), run_time=b.share(0.08))

            def bend(cx, k):
                return lambda p: p + DOWN * k * (1 - ((p[0] - cx) / 1.8) ** 2)
            crack = VMobject(stroke_color=P.BAD, stroke_width=5).set_points_as_corners([[-2.8, 5.75, 0], [-2.75, 5.92, 0], [-2.85, 6.05, 0]])
            self.play(b1.animate.apply_function(bend(-2.8, 0.22)), loads[0].animate.shift(DOWN * 0.22),
                      b2.animate.apply_function(bend(2.8, 0.05)), bar.animate.apply_function(bend(2.8, 0.05)), loads[1].animate.shift(DOWN * 0.05),
                      run_time=b.share(0.15))
            crack.shift(DOWN * 0.2)
            tension = Plate("растяжение — бетон трескается", size=22, color=P.BAD).move_to([-2.8, 4.4, 0])
            self.play(Create(crack), FadeIn(tension), t1.animate.shift(DOWN * 0.0), run_time=b.share(0.12))
            okp = Plate("сталь держит растяжение", size=22, color=P.OK).move_to([2.8, 4.4, 0])
            self.play(FadeIn(okp), Indicate(bar, color=P.REBAR), run_time=b.share(0.12))
            self.play(self.cam_to([0, -1.0, 0], width=9, run_time=b.rest(0.6)))
            self.remove(panel, g1, g2, t1, t2, loads, crack, tension, okp)
        with self.beat("pour") as b:
            truck = MixerTruck(0.55).move_to([10, SURFACE + 0.02, 0], aligned_edge=DOWN).flip(UP)
            truck.add_updater(truck.spin())
            self.add(truck)
            self.play(truck.animate.move_to([5.1, SURFACE + 0.02, 0], aligned_edge=DOWN), self.cam_to([1.2, -0.6, 0], width=11, run_time=b.share(0.3)),
                      run_time=b.share(0.3), rate_func=rate_functions.ease_out_cubic)
            conc = f.copy().set_fill(c("#9AA0A6"), 1)
            self.play(A.pour(conc), run_time=b.share(0.45))
            self.play(truck.animate.shift(RIGHT * 6), run_time=b.rest(0.4))
            truck.clear_updaters()
            self.remove(truck)
        with self.beat("cure") as b:
            days = ValueTracker(1)
            counter = always_redraw(lambda: Plate(f"День {int(days.get_value())}", size=30).move_to(self.camera.frame.get_center() + UP * 2.2))
            self.add(counter)
            self.play(days.animate.set_value(28), conc.animate.set_fill(P.CONCRETE, 1), FadeOut(fw),
                      run_time=b.share(0.6), rate_func=linear)
            done = Plate("≈ 4 недели в тепле", size=26, color=P.INK).next_to(counter, DOWN, buff=0.2)
            self.play(FadeIn(done), run_time=b.rest(0.4))
            self.remove(counter, done)
        with self.beat("skis") as b:
            panel = Rectangle(width=11, height=6.5, fill_color=c("#EAF4FB"), fill_opacity=1, stroke_width=0).move_to([0, 6, 0])
            snow = Rectangle(width=11, height=2.2, fill_color="#FFFFFF", fill_opacity=1, stroke_color=P.COLD, stroke_width=2).move_to([0, 4.0, 0])
            self.play(self.cam_to([0, 6, 0], width=10, run_time=b.share(0.12)))
            self.add(panel, snow)
            p1 = Person(1.6, "owner").move_to([-2.5, 5.1, 0], aligned_edge=DOWN)
            p2 = Person(1.6, "owner").move_to([2.5, 5.1, 0], aligned_edge=DOWN)
            skis = Line([1.3, 5.08, 0], [3.7, 5.08, 0], stroke_color=P.ACCENT, stroke_width=9)
            self.play(FadeIn(p1), FadeIn(p2), Create(skis), run_time=b.share(0.12))
            hole = Ellipse(width=0.8, height=0.25, fill_color=c("#D6E6F2"), fill_opacity=1, stroke_width=0).move_to([-2.5, 5.1, 0])
            self.add_foreground_mobject(snow) if False else None
            self.play(p1.animate.shift(DOWN * 0.6), FadeIn(hole), run_time=b.share(0.15))
            front = Rectangle(width=1.0, height=0.62, fill_color="#FFFFFF", fill_opacity=1, stroke_width=0).move_to([-2.5, 4.79, 0])
            self.add(front)
            tags = VGroup(Plate("тонет", size=24, color=P.BAD).move_to([-2.5, 7.3, 0]), Plate("держится", size=24, color=P.OK).move_to([2.5, 7.3, 0]))
            self.play(FadeIn(tags), run_time=b.share(0.12))
            # обратно к дому: стрелки нагрузки расходятся по плите
            self.play(self.cam_to([0, -0.2, 0], width=11, run_time=b.share(0.15)))
            self.remove(panel, snow, p1, p2, skis, hole, front, tags)
            ghost = VGroup(house.walls.copy(), house.slab.copy(), house.gable.copy(), house.roof_cover.copy()).set_opacity(0.35)
            self.play(FadeIn(ghost), run_time=b.share(0.1))
            big = Arrow([0, 3.6, 0], [0, f.get_top()[1] + 0.1, 0], buff=0, color=P.ACCENT, stroke_width=10)
            small = VGroup(*[Arrow([x, f.get_bottom()[1], 0], [x, f.get_bottom()[1] - 0.6, 0], buff=0, color=P.ACCENT,
                                   stroke_width=4, max_tip_length_to_length_ratio=0.35) for x in np.linspace(-2.4, 2.4, 9)])
            self.play(GrowArrow(big), run_time=b.share(0.1))
            self.play(LaggedStart(*[GrowArrow(a) for a in small], lag_ratio=0.08), run_time=b.rest(0.6))


class S07Walls(StudioScene):
    """Кладка: газобетон, перевязка швов, перемычки."""

    def construct(self):
        d = site(6)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "material": [("стены", "point", "block"), ("газобетона", "explain", None), ("пузырьков", "point", "pop")],
            "bond": [("полблока", "explain", "block"), ("швы", "point", None), ("целое", "thumb", "ding")],
            "lintel": [("пустота", "point", None), ("перемычку", "point", "thud"), ("держит", "thumb", None)],
        }
        self.host = host(self, -4.1, 6, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=11).move_to([0, 0.2, 0])
        with self.beat("material") as b:
            self.play(A.build_rows(house.walls[:4], run_time=b.share(0.5)))
            # крупно: блок с пузырьками воздуха
            blk = RoundedRectangle(width=2.6, height=1.3, corner_radius=0.05, fill_color=P.AERATED, fill_opacity=1, stroke_color=P.INK,
                                   stroke_width=S.OUTLINE).move_to([3.6, 2.4, 0])
            rng = np.random.default_rng(2)
            pores = VGroup(*[Circle(radius=rng.uniform(0.03, 0.08), fill_color=c("#D4D1C8"), fill_opacity=1, stroke_width=0)
                             .move_to([3.6 + rng.uniform(-1.2, 1.2), 2.4 + rng.uniform(-0.55, 0.55), 0]) for _ in range(70)])
            tag = Plate("газобетон: внутри пузырьки воздуха", size=22).next_to(blk, UP, buff=0.15)
            self.play(FadeIn(blk, scale=0.8), run_time=b.share(0.15))
            self.play(LaggedStart(*[GrowFromCenter(p) for p in pores], lag_ratio=0.01), FadeIn(tag), run_time=b.rest(0.6))
        with self.beat("bond") as b:
            self.play(FadeOut(VGroup(blk, pores, tag)), A.build_rows(house.walls[4:], run_time=b.share(0.45)), run_time=b.share(0.45))
            # подсветка смещённых швов
            joints = VGroup()
            for i, row in enumerate(house.walls[:6]):
                for blkm in list(row.family_members_with_points())[:3]:
                    x = blkm.get_right()[0]
                    joints.add(Line([x, blkm.get_bottom()[1], 0], [x, blkm.get_top()[1], 0], stroke_color=P.ACCENT, stroke_width=5))
            self.play(self.cam_to([-1.6, 0.0, 0], width=5, run_time=b.share(0.2)), Create(joints), run_time=b.share(0.25))
            self.play(Indicate(joints, color=P.OK), run_time=b.rest(0.4))
        with self.beat("lintel") as b:
            self.play(FadeOut(joints), self.cam_to([0, 0.3, 0], width=9, run_time=b.share(0.25)))
            self.play(LaggedStart(*[A.drop_in(l, 0.8) for l in house.lintels], lag_ratio=0.3), run_time=b.share(0.35))
            cl = Callout("Перемычка", house.lintels[0].get_top(), direction=UP + LEFT, length=0.7, size=24)
            arrows = VGroup(*[Arrow(l.get_top() + UP * 0.7, l.get_top(), buff=0, color=P.ACCENT, stroke_width=5) for l in house.lintels])
            self.play(cl.appear(run_time=b.share(0.2)), LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=b.share(0.2))
            self.play(FadeOut(arrows), run_time=b.rest(0.3))


class S08Slab(StudioScene):
    """Армопояс и перекрытие."""

    def construct(self):
        d = site(7)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "belt": [("пояс", "point", "pour"), ("связывает", "explain", None)],
            "slab": [("перекрытие", "point", "thud"), ("потолок", "point_down", None), ("пол", "point", None), ("прогибаться", "no", None)],
        }
        self.host = host(self, -3.7, 7, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=9).move_to([0, 0.6, 0])
        with self.beat("belt") as b:
            bl = belt(house)
            self.play(A.pour(bl[0]), run_time=b.share(0.35))
            self.play(Create(bl[1]), run_time=b.share(0.2))
            cb = Callout("Армопояс", bl.get_right() + LEFT * 0.3, direction=UP + LEFT, length=0.6, size=24)
            self.play(cb.appear(run_time=b.share(0.2)))
            arrows = VGroup(*[Arrow(bl.get_left() + RIGHT * 0.2, bl.get_left() + LEFT * 0.4 + RIGHT * 0.2, buff=0, color=P.ACCENT, stroke_width=4).flip(),
                              ])
            self.play(Circumscribe(bl, color=P.ACCENT, buff=0.05), run_time=b.rest(0.3))
        with self.beat("slab") as b:
            self.play(FadeOut(cb), A.drop_in(house.slab, 0.8), run_time=b.share(0.2))
            up = Plate("пол 2-го этажа", size=24).next_to(house.slab, UP, buff=0.35)
            dn = Plate("потолок 1-го этажа", size=24).next_to(house.slab, DOWN, buff=0.35)
            self.play(FadeIn(up, shift=DOWN * 0.2), FadeIn(dn, shift=UP * 0.2), run_time=b.share(0.2))
            man = Person(0.9, "owner").move_to(house.slab.get_top() + LEFT * 1.0, aligned_edge=DOWN)
            sofa = VGroup(RoundedRectangle(width=1.0, height=0.3, corner_radius=0.08, fill_color=P.COLD, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5),
                          RoundedRectangle(width=1.0, height=0.25, corner_radius=0.08, fill_color=P.COLD, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5).shift(UP * 0.25 + RIGHT * 0.0)
                          ).move_to(house.slab.get_top() + RIGHT * 1.0, aligned_edge=DOWN)
            self.play(FadeOut(up), A.pop_in(man), A.pop_in(sofa), run_time=b.share(0.2))
            ok = Plate("не прогибается", size=24, color=P.OK).next_to(sofa, RIGHT, buff=0.3)
            self.play(house.slab.animate.stretch(0.85, 1), run_time=b.share(0.07), rate_func=there_and_back)
            self.play(FadeIn(ok), run_time=b.rest(0.3))


class S09Roof(StudioScene):
    """Стропила, жёсткость треугольника, кровельный пирог, снег."""

    def construct(self):
        d = site(8)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "rafters": [("крышу", "point", "hammer"), ("треугольниками", "explain", None)],
            "triangle": [("треугольники", "think", None), ("пальцем", "point", "crack"), ("треугольник", "thumb", None), ("тысячи", "explain", None)],
            "layers": [("плёнка", "point", "whoosh"), ("обрешётка", "point", "hammer"), ("кровля", "point", "thud")],
            "snow": [("тонны", "surprise", "wind"), ("выдерживать", "thumb", "ding")],
        }
        self.host = host(self, -4.2, 8, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=10).move_to([0, 0.9, 0])
        with self.beat("rafters") as b:
            self.play(FadeIn(house.gable), LaggedStart(*[Create(l) for l in house.roof_frame], lag_ratio=0.25),
                      self.cam_to([0, 1.5, 0], width=9, run_time=b.share(0.6)), run_time=b.share(0.6))
            tri = Polygon(house.roof_frame[0].get_start(), house.roof_frame[1].get_end(), house.roof_frame[1].get_start(),
                          stroke_color=P.ACCENT, stroke_width=6)
            self.play(Create(tri), run_time=b.rest(0.3))
        with self.beat("triangle") as b:
            self.play(FadeOut(tri), self.cam_to([0, 9, 0], width=10, run_time=b.share(0.12)))
            panel = Rectangle(width=11, height=6.5, fill_color=P.PAPER, fill_opacity=1, stroke_width=0).move_to([0, 9, 0])
            self.add(panel)
            sq_pts = [np.array(p) for p in ([-4, 8, 0], [-1.6, 8, 0], [-1.6, 10.4, 0], [-4, 10.4, 0])]
            tr_pts = [np.array(p) for p in ([1.4, 8, 0], [3.8, 8, 0], [2.6, 10.4, 0])]
            sq = Polygon(*sq_pts, stroke_color=P.WOOD_DARK, stroke_width=10)
            tr = Polygon(*tr_pts, stroke_color=P.WOOD_DARK, stroke_width=10)
            jd = VGroup(*[Dot(p, radius=0.09, color=P.INK) for p in sq_pts + tr_pts])
            self.play(Create(sq), Create(tr), FadeIn(jd), run_time=b.share(0.15))
            push = VGroup(Arrow([-5.4, 10.4, 0], [-4.1, 10.4, 0], buff=0, color=P.ACCENT, stroke_width=7),
                          Arrow([0.2, 10.4, 0], [2.4, 10.4, 0], buff=0, color=P.ACCENT, stroke_width=7))
            self.play(GrowArrow(push[0]), run_time=b.share(0.07))
            sheared = [sq_pts[0], sq_pts[1], sq_pts[2] + RIGHT * 1.3 + DOWN * 0.4, sq_pts[3] + RIGHT * 1.3 + DOWN * 0.4]
            self.play(sq.animate.set_points_as_corners(sheared + [sheared[0]]),
                      *[jd[i].animate.move_to(sheared[i]) for i in range(4)], push[0].animate.shift(RIGHT * 1.3 + DOWN * 0.4),
                      run_time=b.share(0.15))
            self.play(GrowArrow(push[1]), run_time=b.share(0.07))
            self.play(Wiggle(tr, scale_value=1.02, rotation_angle=0.01 * TAU), run_time=b.share(0.12))
            t1 = Plate("складывается", size=24, color=P.BAD).move_to([-2.2, 7.3, 0])
            t2 = Plate("держит форму", size=24, color=P.OK).move_to([2.6, 7.3, 0])
            self.play(FadeIn(t1), FadeIn(t2), run_time=b.share(0.1))
            self.play(self.cam_to([0, 1.5, 0], width=9, run_time=b.rest(0.6)))
            self.remove(panel, sq, tr, jd, push, t1, t2)
        with self.beat("layers") as b:
            rb = house.wall_top + SPEC.slab_h
            apex = np.array([0, rb + SPEC.roof_h, 0])
            L, R = np.array([house.left - SPEC.overhang, rb - 0.05, 0]), np.array([house.right + SPEC.overhang, rb - 0.05, 0])
            mem = VGroup(Line(L + UP * 0.07, apex + UP * 0.07), Line(R + UP * 0.07, apex + UP * 0.07)).set_stroke(P.COLD, 6)
            bat = VGroup()
            for a, bpt in ((L, apex), (R, apex)):
                for t in np.linspace(0.08, 0.92, 7):
                    p = a + (bpt - a) * t + UP * 0.12
                    bat.add(Square(0.09, fill_color=P.WOOD, fill_opacity=1, stroke_color=P.INK, stroke_width=1).move_to(p))
            cm = Callout("Плёнка от влаги", mem[0].point_from_proportion(0.4), direction=UP + LEFT, length=0.7, size=22)
            self.play(Create(mem), cm.appear(run_time=b.share(0.25)), run_time=b.share(0.25))
            cb = Callout("Обрешётка", bat[10].get_center(), direction=UP + RIGHT, length=0.7, size=22)
            self.play(FadeOut(cm), LaggedStart(*[GrowFromCenter(x) for x in bat], lag_ratio=0.04), cb.appear(run_time=b.share(0.25)),
                      run_time=b.share(0.25))
            self.play(FadeOut(cb), LaggedStart(*[A.drop_in(p, 0.5) for p in house.roof_cover], lag_ratio=0.4), run_time=b.share(0.25))
            rain = VGroup(*[Line([x, 4.0, 0], [x - 0.08, 3.7, 0], stroke_color=P.WATER, stroke_width=3) for x in np.linspace(-3, 3, 14)])
            self.play(LaggedStart(*[r.animate.shift(DOWN * 1.2 + LEFT * 0.1).set_opacity(0) for r in rain], lag_ratio=0.05), run_time=b.rest(0.4))
        with self.beat("snow") as b:
            flakes = sim_snow(self, n=70, area=(-5, 5, 4.5))
            self.add(flakes)
            rb = house.wall_top + SPEC.slab_h
            apex = np.array([0, rb + SPEC.roof_h + 0.3, 0])
            Lp = np.array([house.left - SPEC.overhang - 0.15, rb + 0.08, 0])
            Rp = np.array([house.right + SPEC.overhang + 0.15, rb + 0.08, 0])
            cap = VGroup(snow_cap([Lp, apex], 0.18), snow_cap([apex, Rp], 0.18))
            self.play(LaggedStart(*[GrowFromEdge(cp, DOWN) for cp in cap], lag_ratio=0.2), run_time=b.share(0.4))
            loads = VGroup(*[Arrow(p + UP * 0.9, p + UP * 0.25, buff=0, color=P.ACCENT, stroke_width=5)
                             for p in [Lp + (apex - Lp) * t for t in (0.3, 0.6)] + [Rp + (apex - Rp) * t for t in (0.3, 0.6)]])
            t = Plate("тонны снега", size=26).move_to([0, apex[1] + 1.3, 0])
            self.play(LaggedStart(*[GrowArrow(a) for a in loads], lag_ratio=0.15), FadeIn(t), run_time=b.share(0.3))
            self.play(Indicate(house.roof_frame, color=P.OK), run_time=b.rest(0.3))


class S10Openings(StudioScene):
    """Окна и двери, монтажный шов."""

    def construct(self):
        d = site(9)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "install": [("окна", "point", "pop"), ("дверь", "point", "pop")],
            "gap": [("интересное", "explain", None), ("щель", "point", "whoosh"), ("пеной", "explain", None)],
            "careless": [("небрежно", "no", "buzz"), ("холод", "surprise", "wind"), ("монтаж", "thumb", "ding")],
        }
        self.host = host(self, -4.2, 9, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=10).move_to([0, 0.8, 0])
        with self.beat("install") as b:
            self.play(LaggedStart(*[A.pop_in(w) for w in house.windows], A.pop_in(house.door), lag_ratio=0.35), run_time=b.rest(0.6))
        with self.beat("gap") as b:
            self.play(self.cam_to([0, 9, 0], width=10, run_time=b.share(0.15)))
            panel = Rectangle(width=11, height=6.5, fill_color=P.PAPER, fill_opacity=1, stroke_width=0).move_to([0, 9, 0])
            self.add(panel)
            wall = Rectangle(width=2.4, height=3.4, fill_color=P.AERATED, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([-2.4, 9.2, 0])
            frame_ = Rectangle(width=0.7, height=3.4, fill_color="#FFFFFF", fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([0.05, 9.2, 0])
            glass = Rectangle(width=2.2, height=3.4, fill_color=P.GLASS, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([1.5, 9.2, 0])
            gap = Rectangle(width=0.5, height=3.4, fill_color=P.PAPER, fill_opacity=1, stroke_color=P.INK_SOFT, stroke_width=1).move_to([-0.95, 9.2, 0])
            outside = label("улица", 22, P.INK_SOFT).move_to([-2.4, 11.6, 0]).shift(LEFT * 0.0)
            tags = VGroup(label("стена", 22).move_to([-2.4, 7.2, 0]), label("рама", 22).move_to([0.05, 7.2, 0]), label("стекло", 22).move_to([1.5, 7.2, 0]))
            self.play(FadeIn(wall), FadeIn(gap), FadeIn(frame_), FadeIn(glass), FadeIn(tags), run_time=b.share(0.15))
            gap_tag = Plate("щель", size=24, color=P.ACCENT).next_to(gap, UP, buff=0.2)
            self.play(FadeIn(gap_tag), Indicate(gap, color=P.ACCENT), run_time=b.share(0.12))
            rng = np.random.default_rng(5)
            foam = VGroup(*[Circle(radius=rng.uniform(0.06, 0.11), fill_color=P.SUN, fill_opacity=1, stroke_color=P.MACHINE_DARK, stroke_width=1)
                            .move_to([-0.95 + rng.uniform(-0.17, 0.17), 9.2 + rng.uniform(-1.6, 1.6), 0]) for _ in range(70)])
            self.play(LaggedStart(*[GrowFromCenter(f) for f in foam], lag_ratio=0.005), run_time=b.share(0.2))
            tape_out = Rectangle(width=0.08, height=3.4, fill_color=P.COLD, fill_opacity=1, stroke_width=0).move_to([-1.24, 9.2, 0])
            tape_in = Rectangle(width=0.08, height=3.4, fill_color=P.INK_SOFT, fill_opacity=1, stroke_width=0).move_to([-0.66, 9.2, 0])
            tape_out.rotate(0)
            ct = VGroup(Plate("пена + ленты", size=20).move_to([-0.95, 11.25, 0]))
            self.play(GrowFromEdge(tape_out, UP), GrowFromEdge(tape_in, UP), FadeIn(ct), FadeOut(gap_tag), run_time=b.rest(0.6))
        with self.beat("careless") as b:
            holes = VGroup(*[Rectangle(width=0.4, height=0.5, fill_color=P.PAPER, fill_opacity=1, stroke_width=0).move_to([-0.95, y, 0]) for y in (10.0, 8.4)])
            self.play(FadeIn(holes), FadeOut(tape_out), FadeOut(tape_in), FadeOut(ct), run_time=b.share(0.15))
            cold = VGroup(*[Arrow([-4, y, 0], [1.0, y, 0], buff=0, color=P.COLD, stroke_width=6) for y in (10.0, 8.4)])
            drops = VGroup(*[Dot([-0.95 + rng.uniform(-0.2, 0.2), 9.2 + rng.uniform(-1.4, 1.4), 0], radius=0.05, color=P.WATER) for _ in range(12)])
            self.play(LaggedStart(*[GrowArrow(a) for a in cold], lag_ratio=0.3), run_time=b.share(0.25))
            self.play(FadeIn(drops, lag_ratio=0.1), foam.animate.set_fill(c("#C9A227"), 1), run_time=b.share(0.2))
            bad = Plate("холод и сырость", size=26, color=P.BAD).move_to([2.9, 11.25, 0])
            self.play(FadeIn(bad), run_time=b.share(0.15))
            self.play(self.cam_to([0, 0.8, 0], width=10, run_time=b.rest(0.5)))


class S11Utilities(StudioScene):
    """Вода, канализация, электричество, вентиляция — дом становится прозрачным."""

    def construct(self):
        d = site(10)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "intro": [("коробка", "explain", "whoosh"), ("вены", "point", None)],
            "water": [("воду", "point", "water"), ("уклоном", "explain", None), ("насосов", "thumb", None)],
            "power": [("кабели", "point", "click"), ("прячут", "explain", None)],
            "air": [("дышать", "explain", "wind"), ("плесень", "no", "buzz")],
        }
        self.host = host(self, 3.7, 10, facing=-1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=12).move_to([0, 0.2, 0])
        y0, y1 = house.wall_y0, house.wall_top
        with self.beat("intro") as b:
            interior = Rectangle(width=SPEC.width - 0.1, height=y1 - y0, fill_color=c("#FFF7E8"), fill_opacity=1, stroke_width=0).move_to([0, (y0 + y1) / 2, 0])
            self.play(house.walls.animate.set_opacity(0.18), FadeIn(interior), house.windows.animate.set_opacity(0.3), house.door.animate.set_opacity(0.3),
                      run_time=b.share(0.4))
            self.bring_to_front(house.walls)
            icons = VGroup(Plate("вода", size=24, color=P.WATER), Plate("канализация", size=24, color=P.INK_SOFT),
                           Plate("электричество", size=24, color=P.MACHINE_DARK), Plate("вентиляция", size=24, color=P.COLD)).arrange(RIGHT, buff=0.3)
            icons.move_to([0, 3.0, 0])
            self.play(LaggedStart(*[FadeIn(i, shift=DOWN * 0.2) for i in icons], lag_ratio=0.2), run_time=b.rest(0.5))
        with self.beat("water") as b:
            # скважина слева, вода по трубе в дом
            well = Rectangle(width=0.25, height=3.2, fill_color=P.METAL, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN).move_to([-5.0, SURFACE - 1.5, 0])
            wpath = VMobject().set_points_as_corners([[-5.0, SURFACE - 2.8, 0], [-5.0, SURFACE - 1.0, 0], [-1.6, SURFACE - 1.0, 0],
                                                      [-1.6, y0 + 0.4, 0], [-1.6, y1 - 0.5, 0], [-0.6, y1 - 0.5, 0]])
            wpipe = wpath.copy().set_stroke(P.WATER, 7)
            self.play(FadeIn(well), Create(wpipe), run_time=b.share(0.3))
            wflow = Flow(wpath, color="#FFFFFF", n=14, radius=0.045, speed=0.35)
            self.add(wflow)
            sep = RoundedRectangle(width=1.4, height=0.9, corner_radius=0.2, fill_color=P.CONCRETE, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([5.2, SURFACE - 1.2, 0])
            spath = VMobject().set_points_as_corners([[1.2, y0 + 0.3, 0], [1.2, SURFACE - 0.7, 0], [4.5, SURFACE - 1.05, 0]])
            spipe = spath.copy().set_stroke(P.INK_SOFT, 9)
            self.play(FadeIn(sep), Create(spipe), run_time=b.share(0.3))
            sflow = Flow(spath, color=c("#8D6E63"), n=8, radius=0.05, speed=0.3)
            self.add(sflow)
            slope = Plate("уклон", size=22).move_to([3.0, SURFACE - 0.4, 0])
            self.play(FadeIn(slope), Indicate(spipe, color=P.ACCENT), run_time=b.rest(0.4))
        with self.beat("power") as b:
            panel_box = Rectangle(width=0.4, height=0.55, fill_color=P.INK_SOFT, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([-2.0, y0 + 1.0, 0])
            routes = [
                [[-2.0, y0 + 1.27, 0], [-2.0, y1 - 0.15, 0], [2.2, y1 - 0.15, 0]],
                [[-1.8, y0 + 1.0, 0], [2.2, y0 + 1.0, 0], [2.2, y0 + 0.5, 0]],
                [[-2.0, y1 - 0.15, 0], [-2.0, y1 + 0.2, 0], [0.0, y1 + 0.2, 0]],
            ]
            cables = VGroup(*[VMobject().set_points_as_corners(r).set_stroke(P.ELECTRIC, 5) for r in routes])
            self.play(FadeIn(panel_box), LaggedStart(*[Create(cb) for cb in cables], lag_ratio=0.3), run_time=b.share(0.4))
            sparks = VGroup(*[Flow(cb.copy(), color=P.MACHINE_DARK, n=6, radius=0.04, speed=0.6) for cb in cables])
            self.add(sparks)
            lamp = VGroup(Circle(radius=0.6, fill_color=P.SUN, fill_opacity=0.25, stroke_width=0), Circle(radius=0.12, fill_color=P.SUN, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5)).move_to([0.0, y1 - 0.35, 0])
            self.play(FadeIn(lamp, scale=0.5), run_time=b.share(0.2))
            hide = Plate("всё прячут до отделки", size=24).move_to([0, 3.0, 0])
            self.play(FadeOut(icons), FadeIn(hide), run_time=b.rest(0.3))
        with self.beat("air") as b:
            self.play(FadeOut(hide), run_time=b.share(0.1))
            apath = VMobject().set_points_smoothly([[house.left - 1.5, y0 + 1.6, 0], [house.left + 0.5, y0 + 1.5, 0], [0.5, y0 + 1.0, 0],
                                                    [1.5, y1 - 0.4, 0], [1.6, y1 + 1.3, 0], [1.6, y1 + 2.6, 0]])
            aflow = Flow(apath, color=P.COLD, n=16, radius=0.07, speed=0.25)
            duct = Rectangle(width=0.25, height=1.6, fill_color=P.METAL, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN).move_to([1.6, y1 + 1.6, 0])
            self.play(FadeIn(duct), FadeIn(aflow), run_time=b.share(0.25))
            fog = VGroup(*[Dot(house.windows[0][0].get_center() + np.array([x, y, 0]), radius=0.04, color="#FFFFFF") for x in (-0.25, 0, 0.2) for y in (-0.3, 0.1, 0.35)])
            self.play(FadeIn(fog), run_time=b.share(0.15))
            self.play(FadeOut(fog), run_time=b.rest(0.4))


class S12Insulation(StudioScene):
    """Теплопотери и утеплитель."""

    def construct(self):
        d = site(10)
        d["bg"].set_fill(color=[c("#DCE7F0"), c("#9DB4C8")], opacity=1)
        d["sun"].set_opacity(0)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "loss": [("мороз", "shrug", "wind"), ("наружу", "point", None)],
            "insulate": [("утепляют", "point", "whoosh"), ("утеплителя", "thumb", None)],
            "fact": [("любопытный", "think", "pop"), ("греет", "no", None), ("воздуха", "explain", None), ("пуховик", "thumb", "ding")],
        }
        self.host = host(self, -4.8, 10, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=11).move_to([0, 1.0, 0])
        flakes = sim_snow(self, n=50, area=(-6, 6, 5))
        self.add(flakes)
        y0, y1 = house.wall_y0, house.wall_top
        rb = y1 + SPEC.slab_h

        def heat_paths(strength):
            paths = [Line([house.left + 0.3, y, 0], [house.left - 1.6, y, 0]) for y in (y0 + 0.6, y0 + 1.6)]
            paths += [Line([house.right - 0.3, y, 0], [house.right + 1.6, y, 0]) for y in (y0 + 0.6, y0 + 1.6)]
            paths += [Line([x, rb + 0.2, 0], [x * 1.4, rb + SPEC.roof_h + 1.4, 0]) for x in (-1.2, 1.2)]
            paths += [Line([x, y0 + 0.1, 0], [x, y0 - 1.0, 0]) for x in (-1.0, 1.0)]
            return VGroup(*[Flow(p, color=P.HEAT, n=strength, radius=0.07, speed=0.4) for p in paths])
        with self.beat("loss") as b:
            temps = VGroup(Plate("+22°", size=30, color=P.HEAT).move_to([0, y0 + 1.2, 0]), Plate("−15°", size=30, color=P.COLD).move_to([-4.4, 3.0, 0]))
            self.play(FadeIn(temps), run_time=b.share(0.2))
            heat = heat_paths(8)
            self.play(FadeIn(heat), run_time=b.share(0.2))
            self.wait(b.rest(0.3))
        with self.beat("insulate") as b:
            ins = insulation(house)
            self.play(LaggedStart(*[GrowFromEdge(p, DOWN) for p in ins], lag_ratio=0.3), run_time=b.share(0.5))
            weak = heat_paths(2)
            for f in weak:
                f.speed = 0.15
            self.play(FadeOut(heat), FadeIn(weak), run_time=b.share(0.25))
            self.wait(b.rest(0.3))
        with self.beat("fact") as b:
            self.play(self.cam_to([0, 10, 0], width=10, run_time=b.share(0.12)))
            panel = Rectangle(width=11, height=6.5, fill_color=P.PAPER, fill_opacity=1, stroke_width=0).move_to([0, 10, 0])
            self.add(panel)
            box = Rectangle(width=6, height=3.6, fill_color=c("#FFF3C4"), fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE).move_to([0, 10, 0])
            rng = np.random.default_rng(8)
            fibers = VGroup(*[Line([rng.uniform(-2.9, 2.9), rng.uniform(8.3, 11.7), 0], [rng.uniform(-2.9, 2.9), rng.uniform(8.3, 11.7), 0],
                                   stroke_color=P.INSULATION, stroke_width=3) for _ in range(28)])
            fibers.set_stroke(c("#D9A400"), 3)
            air = VGroup(*[Circle(radius=0.16, stroke_color=P.COLD, stroke_width=2.5, fill_color="#FFFFFF", fill_opacity=0.7)
                           .move_to([x, y, 0]) for x in np.linspace(-2.4, 2.4, 7) for y in np.linspace(8.8, 11.2, 4)])
            self.play(FadeIn(box), Create(fibers), run_time=b.share(0.2))
            self.play(LaggedStart(*[GrowFromCenter(a) for a in air], lag_ratio=0.02), run_time=b.share(0.2))
            tag = Plate("неподвижный воздух", size=26).next_to(box, UP, buff=0.2)
            nope = Plate("утеплитель не греет — он удерживает тепло", size=24).next_to(box, DOWN, buff=0.2)
            self.play(FadeIn(tag), run_time=b.share(0.12))
            self.play(FadeIn(nope), run_time=b.rest(0.3))


class S13Finish(StudioScene):
    """Фасад и интерьер."""

    def construct(self):
        d = site(12)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "facade": [("отделка", "explain", "whoosh"), ("одежда", "point", None), ("ветер", "explain", "wind")],
            "inside": [("свет", "point", "click"), ("хочется", "cheer", "ding")],
        }
        self.host = host(self, -4.3, 12, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=10).move_to([0, 0.8, 0])
        y0, y1 = house.wall_y0, house.wall_top
        with self.beat("facade") as b:
            pl = plaster(house)
            self.add(pl[0])
            self.bring_to_front(house.windows, house.door)
            self.play(A.grow_up(pl[0], run_time=b.share(0.45)), run_time=b.share(0.45))
            self.play(FadeIn(pl[1]), run_time=b.share(0.1))
            self.bring_to_front(house.windows, house.door)
            weather = VGroup(*[Line([x, 4.2, 0], [x - 0.15, 3.6, 0], stroke_color=P.WATER, stroke_width=3) for x in np.linspace(-4, -2.5, 4)])
            sun_rays = VGroup(*[Line([4.5, 3.6, 0], [4.5, 3.6, 0] + np.array([np.cos(a), np.sin(a), 0]) * 0.6, stroke_color=P.SUN, stroke_width=4)
                                for a in np.linspace(PI, 1.5 * PI, 4)])
            self.play(FadeIn(weather, shift=DOWN * 0.3), FadeIn(sun_rays), run_time=b.share(0.2))
            self.play(FadeOut(weather), FadeOut(sun_rays), run_time=b.rest(0.3))
        with self.beat("inside") as b:
            inside = Rectangle(width=SPEC.width - 0.1, height=y1 - y0 - 0.05, fill_color=c("#F6EBDD"), fill_opacity=1, stroke_width=0).move_to([0, (y0 + y1) / 2, 0])
            floor = Rectangle(width=SPEC.width - 0.1, height=0.15, fill_color=P.WOOD, fill_opacity=1, stroke_color=P.WOOD_DARK, stroke_width=1.5).move_to([0, y0 + 0.08, 0])
            lamp = VGroup(Line([0, y1 - 0.03, 0], [0, y1 - 0.4, 0], stroke_color=P.INK, stroke_width=2),
                          Circle(radius=0.9, fill_color=P.SUN, fill_opacity=0.18, stroke_width=0).move_to([0, y1 - 0.55, 0]),
                          Circle(radius=0.12, fill_color=P.SUN, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5).move_to([0, y1 - 0.48, 0]))
            door_in = Rectangle(width=0.6, height=1.5, fill_color=P.WOOD, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5).move_to([1.6, y0 + 0.9, 0])
            sofa = RoundedRectangle(width=1.2, height=0.45, corner_radius=0.1, fill_color=P.ACCENT, fill_opacity=1, stroke_color=P.INK, stroke_width=1.5).move_to([-1.3, y0 + 0.4, 0])
            plant = VGroup(Rectangle(width=0.2, height=0.25, fill_color=P.BRICK, fill_opacity=1, stroke_width=0), Circle(radius=0.22, fill_color=P.GRASS, fill_opacity=1, stroke_width=0).shift(UP * 0.3)).move_to([-2.2, y0 + 0.35, 0])
            people = VGroup(Person(1.1, "owner").move_to([0.4, y0 + 0.15, 0], aligned_edge=DOWN))
            self.play(self.cam_to([0, (y0 + y1) / 2, 0], width=6.5, run_time=b.share(0.25)), FadeIn(inside), FadeIn(floor), run_time=b.share(0.25))
            self.play(LaggedStart(A.pop_in(door_in), A.pop_in(sofa), A.pop_in(plant), FadeIn(lamp), A.pop_in(people[0]), lag_ratio=0.3), run_time=b.share(0.45))
            self.wait(b.rest(0.3))


class S14Landscape(StudioScene):
    """Благоустройство, вид сверху."""
    BG = P.GRASS

    def construct(self):
        W, H = 5.0, 4.0
        ground = Rectangle(width=22, height=13, fill_color=P.TOPSOIL, fill_opacity=1, stroke_width=0)
        lawn = grass_top(22, 13, seed=9)
        stripped = Rectangle(width=9, height=7, fill_color=P.LOAM, fill_opacity=1, stroke_width=0)
        roof = house_top(W, H)
        pile = VGroup(Ellipse(width=2.4, height=1.6, fill_color=P.TOPSOIL, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN),
                      Ellipse(width=1.3, height=0.8, fill_color=c("#7A5233"), fill_opacity=1, stroke_width=0).shift(UP * 0.15 + LEFT * 0.1)).move_to([5.6, 2.6, 0])
        old_trees = VGroup(*[tree_top(r, k).move_to(p) for r, k, p in [(0.8, "round", [-5.8, 2.4, 0]), (0.6, "pine", [-6.3, 0.6, 0]), (0.9, "pine", [6.2, -2.0, 0])]])
        roof.set_z_index(5); pile.set_z_index(6); old_trees.set_z_index(6)
        self.add(ground, lawn, stripped, roof, pile, old_trees)
        lawn_patch = grass_top(9, 7, seed=11)
        with self.beat("soil_back") as b:
            self.play(pile.animate.scale(1.12), rate_func=there_and_back, run_time=b.share(0.2))
            dirt = stripped.copy().set_fill(P.TOPSOIL, 1)
            self.play(pile.animate.scale(0.05).move_to([3.5, 2.0, 0]).set_opacity(0), FadeIn(dirt), run_time=b.share(0.3))
            self.play(FadeIn(lawn_patch), run_time=b.share(0.25))
            beds = VGroup(*[VGroup(Ellipse(width=1.4, height=0.6, fill_color=P.TOPSOIL, fill_opacity=1, stroke_width=0),
                                   *[Dot([dx, dy, 0], radius=0.08, color=col) for dx, dy, col in [(-0.4, 0, P.ACCENT), (0, 0.1, P.SUN), (0.4, -0.05, "#FFFFFF")]])
                            .move_to(p) for p in ([-3.4, -2.6, 0], [3.4, -2.6, 0])])
            self.play(LaggedStart(*[A.pop_in(bd) for bd in beds], lag_ratio=0.3), run_time=b.rest(0.4))
        with self.beat("apron") as b:
            ring = Rectangle(width=W + 1.4, height=H + 1.4, fill_color=P.CONCRETE, fill_opacity=1, stroke_color=P.INK, stroke_width=S.OUTLINE_THIN)
            self.play(GrowFromCenter(ring), run_time=b.share(0.35))
            drops = VGroup()
            for ang in np.linspace(0, TAU, 12, endpoint=False):
                p = np.array([np.cos(ang) * 3.1, np.sin(ang) * 2.6, 0])
                drops.add(Arrow(p * 0.85, p * 1.25, buff=0, color=P.WATER, stroke_width=4, max_tip_length_to_length_ratio=0.4))
            t = Plate("Отмостка", size=28).move_to([0, -3.3, 0])
            self.play(LaggedStart(*[GrowArrow(dp) for dp in drops], lag_ratio=0.05), FadeIn(t), run_time=b.share(0.4))
            self.play(FadeOut(drops), run_time=b.rest(0.3))
        with self.beat("estate") as b:
            gutters = VGroup(*[Line([-W / 2 - 0.2, y, 0], [W / 2 + 0.2, y, 0], stroke_color=P.METAL, stroke_width=7) for y in (H / 2 + 0.22, -H / 2 - 0.22)])
            path = VGroup(*[RoundedRectangle(width=0.7, height=0.45, corner_radius=0.08, fill_color=c("#E9DCC3"), fill_opacity=1, stroke_color=P.INK_SOFT, stroke_width=1)
                            .move_to([0.3 * np.sin(i), -H / 2 - 0.9 - i * 0.6, 0]) for i in range(6)])
            terrace = VGroup(*[Rectangle(width=2.4, height=0.24, fill_color=P.WOOD, fill_opacity=1, stroke_color=P.WOOD_DARK, stroke_width=1).move_to([W / 2 + 1.9, 1.0 - i * 0.26, 0]) for i in range(8)])
            new_trees = VGroup(*[tree_top(r, k).move_to(p) for r, k, p in [(0.5, "round", [-4.2, -0.4, 0]), (0.45, "pine", [4.6, -2.8, 0]), (0.55, "round", [-3.0, 3.0, 0])]])
            self.play(Create(gutters), run_time=b.share(0.15))
            self.play(FadeOut(t), LaggedStart(*[A.pop_in(s) for s in path], lag_ratio=0.15), run_time=b.share(0.25))
            self.play(LaggedStart(*[GrowFromEdge(pl, LEFT) for pl in terrace], lag_ratio=0.08), run_time=b.share(0.2))
            self.play(LaggedStart(*[A.pop_in(tr) for tr in new_trees], lag_ratio=0.25), run_time=b.share(0.2))
            self.play(self.camera.frame.animate.scale(1.08), run_time=b.rest(0.3))


class S15Final(StudioScene):
    """Готовый дом на закате и «рентген» скрытых частей."""

    def construct(self):
        d = site(14, sunset=True)
        add_site(self, d)
        live_backdrop(self, d, birds=False)
        self.cue_table = {
            "done": [("дом", "cheer", "ding", 1.4)],
            "hidden": [("спрятано", "explain", "whoosh"), ("подушка", "point", "pop"), ("арматура", "point", "pop"), ("трубы", "point", "pop"), ("утеплителя", "point", "pop")],
            "outro": [("следующих", "explain", None), ("Оставайтесь", "wave", "ding", 1.6)],
        }
        self.host = host(self, -4.4, 14, facing=1)
        self.drift(0.006)
        house = d["house"]
        self.camera.frame.set(width=14.2).move_to([0, 0.3, 0])
        with self.beat("done") as b:
            self.play(self.cam_to([0, 0.6, 0], width=11, run_time=b.rest(0.6)))
        with self.beat("hidden") as b:
            xr = VGroup(d["plaster"], d["walls"], d["insulation"], d["lintels"], d["belt"])
            self.play(xr.animate.set_opacity(0.25), d["openings"].animate.set_opacity(0.4), self.cam_to([0, -0.3, 0], width=10, run_time=b.share(0.15)),
                      run_time=b.share(0.15))
            items = [
                ("подушка", house.cushion, DOWN + RIGHT),
                ("арматура", house.rebar, DOWN + LEFT),
                ("утеплитель", d["insulation"][0], UP + RIGHT),
            ]
            pipe = VMobject().set_points_as_corners([[1.2, house.wall_y0 + 0.3, 0], [1.2, SURFACE - 0.7, 0], [4.0, SURFACE - 1.0, 0]]).set_stroke(P.INK_SOFT, 8)
            self.play(Create(pipe), run_time=b.share(0.1))
            items.append(("трубы", pipe, DOWN + RIGHT))
            for name, mob, direc in items:
                cl = Callout(name, mob.get_center(), direction=direc, length=0.8, size=24)
                self.play(cl.appear(run_time=b.share(0.16)))
            self.wait(b.rest(0.2))
        with self.beat("outro") as b:
            brand = Plate("Мир строительства", size=48).move_to([0, 2.6, 0])
            nxt = Plate("Дальше: невидимые части дома", size=30).next_to(brand, DOWN, buff=0.3)
            self.play(xr.animate.set_opacity(1), d["openings"].animate.set_opacity(1), self.cam_to([0, 0.8, 0], width=12, run_time=b.share(0.3)),
                      run_time=b.share(0.3))
            self.play(FadeIn(brand, shift=DOWN * 0.2), run_time=b.share(0.2))
            self.play(FadeIn(nxt, shift=UP * 0.2), run_time=b.rest(0.4))
