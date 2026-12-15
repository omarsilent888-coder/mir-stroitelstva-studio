"""Shorts 1: «Дом за 60 секунд» — Серёга строит дом этап за этапом (вертикальный кадр)."""
import numpy as np
from manim import *  # noqa: F401,F403

from studio.scene import StudioScene
from studio.style import P, c
from studio.objects import Hero
from studio.graphics import Plate
from studio.reuse import episode_module
from studio.shorts import header, progress, stage
from studio import anim as A, fx

E1 = episode_module("ep001_dom")
SURFACE = E1.SURFACE


class Short01(StudioScene):
    def construct(self):
        d = E1.site(14)
        house = d["house"]
        for k in ("bg", "sun", "clouds", "ground", "trees"):
            self.add(d[k])
        E1.live_backdrop(self, d)
        self.camera.frame.set(width=6.6).move_to([0, 0.6, 0])
        self.drift(0.004)
        hero = Hero(1.9, "seryoga")
        hero.shift(np.array([-2.7, SURFACE, 0]) - hero.anchor)
        hero.set_z_index(30)
        self.add(hero)
        hero.alive(self)
        self.cue_table = {"hook": [("Показываю", "point", None)],
                          "soil": [("грунт", "point_down", None), ("слои", "explain", None)],
                          "found": [("Копаем", "point", None), ("арматурой", "thumb", None)],
                          "walls": [("стены", "point", None), ("перемычки", "point", None)],
                          "roof": [("кровля", "point", None)],
                          "finish": [("готов", "cheer", "ding"), ("видео", "point", None)]}
        hd = header(self, "ДОМ ЗА 60 СЕКУНД", P.ACCENT)
        bar, step = progress(self, 5)
        tag = [stage(self, "")]

        def set_stage(text, k):
            new = stage(self, text)
            old = tag[0]
            tag[0] = new
            self.sfx("swoosh_down", gain_db=-4)
            return AnimationGroup(FadeOut(old), FadeIn(new), step(k))

        with self.beat("hook") as b:
            self.sfx("whoosh")
            self.play(A.pop_in(hd), FadeIn(bar), run_time=0.6)
            self.play(hero.walk_to(-2.2, run_time=0.8), run_time=0.8)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("soil") as b:
            self.play(set_stage("1. Грунт", 0), run_time=0.6)
            self.at("бурим", lead=0.2)
            x = 1.3
            hole = Line([x, SURFACE, 0], [x, SURFACE, 0], stroke_color=c("#3A2E25"), stroke_width=10)
            self.add(hole)
            self.sfx("drill", dur=1.2)
            self.play(hole.animate.put_start_and_end_on([x, SURFACE, 0], [x, SURFACE - 4.4, 0]), run_time=1.2)
            self.at("слои", lead=0.4)
            y = SURFACE
            labels = VGroup()
            for name, col, h in E1.SOIL:
                labels.add(Plate(name, size=24).move_to([2.15, y - min(h, 1.0) / 2, 0]))
                y -= h
            self.play(LaggedStart(*[A.pop_in(l) for l in labels], lag_ratio=0.25), run_time=1.0)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("found") as b:
            self.at("Копаем", lead=0.2)
            pit = E1.pit_rect()
            self.sfx("dig")
            self.play(FadeOut(labels), FadeOut(hole), set_stage("2. Фундамент", 1), FadeIn(pit, shift=UP * 0.2), run_time=0.6)
            self.at("подушку", lead=0.2)
            self.sfx("dump", gain_db=-4)
            self.play(FadeIn(d["geo"]), A.pour(house.cushion, run_time=0.6), run_time=0.6)
            self.at("заливаем", lead=0.2)
            self.sfx("pour", dur=1.2)
            self.play(FadeIn(house.rebar), run_time=0.3)
            self.play(A.pour(house.foundation, run_time=0.9), run_time=0.9)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("walls") as b:
            self.at("кладём", lead=0.2)
            self.play(set_stage("3. Стены", 2), FadeOut(pit), run_time=0.5)
            rows = list(house.walls)
            n = len(rows)
            t_w = b.until("перемычки", lead=0.2, minimum=1.5)
            for i, row in enumerate(rows):
                if i % 3 == 0:
                    self.sfx("block", delay=t_w * i / n, gain_db=-6)
            self.play(A.build_rows(rows, run_time=t_w, lag=0.5, per_block_lag=0.02), run_time=t_w)
            self.play(FadeIn(d["lintels"], shift=DOWN * 0.2), run_time=0.4)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("roof") as b:
            self.play(set_stage("4. Крыша", 3), FadeIn(d["belt"]), A.drop_in(house.slab, run_time=0.4), run_time=0.5)
            self.at("стропила", lead=0.2)
            self.sfx("hammer", gain_db=-4)
            self.play(FadeIn(house.gable), Create(house.roof_frame), run_time=0.6)
            self.at("кровля", lead=0.2)
            self.play(FadeIn(house.roof_cover, shift=DOWN * 0.3), run_time=0.5)
            self.play(Wait(), run_time=b.rest(0.2))

        with self.beat("finish") as b:
            self.play(set_stage("5. Отделка", 4), FadeIn(d["openings"]), run_time=0.5)
            self.at("утепление", lead=0.2)
            self.play(FadeIn(d["insulation"]), run_time=0.4)
            self.at("штукатурка", lead=0.2)
            self.play(FadeIn(d["plaster"]), FadeIn(d["apron"]), run_time=0.5)
            self.add(d["openings"])
            self.at("готов", lead=0.2)
            done = Plate("ГОТОВО!", size=48, color=P.OK).set_z_index(80).move_to([0, 3.3, 0])
            self.sfx("rise", gain_db=-6)
            self.play(FadeOut(tag[0]), A.pop_in(done), run_time=0.6)
            self.play(Wait(), run_time=b.rest(0.4))
