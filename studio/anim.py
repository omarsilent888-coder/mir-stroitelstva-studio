"""Библиотека универсальных анимационных механизмов студии."""
import numpy as np
from manim import (VGroup, Animation, AnimationGroup, LaggedStart, Succession, FadeIn, FadeOut,
                   GrowFromEdge, DrawBorderThenFill, Transform, UpdateFromAlphaFunc, Wait,
                   rate_functions, UP, DOWN, LEFT, RIGHT)


def _fade(m, k):
    """Умножает прозрачность всех частей объекта на k, сохраняя исходные соотношения."""
    if k >= 1:
        return m
    for sub in m.family_members_with_points():
        sub.set_fill(opacity=sub.get_fill_opacity() * k, family=False)
        sub.set_stroke(opacity=sub.get_stroke_opacity() * k, family=False)
    return m


def drop_in(mob, height=0.6, run_time=0.6):
    """Объект «опускается» на место с лёгким отскоком (укладка блока, монтаж плиты)."""
    target = mob.copy()
    _fade(mob.shift(UP * height), 0)

    def upd(m, a):
        m.become(_fade(target.copy().shift(UP * height * (1 - a)), min(1, a * 2.5)))
    return UpdateFromAlphaFunc(mob, upd, run_time=run_time,
                               rate_func=rate_functions.ease_out_back)


def build_rows(rows, run_time=3.0, lag=0.25, per_block_lag=0.08):
    """Послойная сборка: ряды по очереди, внутри ряда — блок за блоком."""
    anims = []
    for row in rows:
        blocks = [b for b in row.family_members_with_points()]
        anims.append(LaggedStart(*[drop_in(b, height=0.35, run_time=0.4) for b in blocks],
                                 lag_ratio=per_block_lag))
    return LaggedStart(*anims, lag_ratio=lag, run_time=run_time)


def grow_up(mob, run_time=1.0):
    """Рост снизу вверх (заливка бетона, насыпь)."""
    return GrowFromEdge(mob, DOWN, run_time=run_time, rate_func=rate_functions.ease_out_cubic)


def pour(mob, run_time=1.5):
    """«Заливка»: заполнение формы снизу вверх через маску высоты."""
    target = mob.copy()
    bottom = mob.get_bottom()[1]
    h = mob.height

    def upd(m, a):
        a = max(a, 0.001)
        m.become(target.copy().stretch(a, 1, about_point=[target.get_center()[0], bottom, 0]))
    return UpdateFromAlphaFunc(mob, upd, run_time=run_time, rate_func=rate_functions.ease_in_out_sine)


def pop_in(mob, run_time=0.5):
    """Появление с лёгким «пружинящим» масштабом (иконки, деревья, указатели)."""
    target = mob.copy()

    def upd(m, a):
        s = max(rate_functions.ease_out_back(a), 0.001)
        m.become(_fade(target.copy().scale(s, about_point=target.get_bottom()), min(1, a * 3)))
    return UpdateFromAlphaFunc(mob, upd, run_time=run_time)


def explode(group, vector_fn, run_time=1.5):
    """Взрыв-схема: каждый элемент отъезжает по своему вектору (vector_fn(i, mob))."""
    return AnimationGroup(*[m.animate.shift(vector_fn(i, m)) for i, m in enumerate(group)],
                          run_time=run_time, rate_func=rate_functions.ease_in_out_cubic)


def remove_soil(rect, run_time=1.0):
    """Выемка грунта: прямоугольник «пустоты» вырастает сверху вниз."""
    return GrowFromEdge(rect, UP, run_time=run_time, rate_func=rate_functions.ease_in_out_sine)
