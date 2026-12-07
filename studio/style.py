"""Единый визуальный язык студии «Мир строительства».

Все объекты берут цвета, толщины линий и шрифты только отсюда,
чтобы повторяющиеся элементы выглядели одинаково во всех выпусках.
"""
from manim import ManimColor

FONT = "Inter"            # основной шрифт подписей (кириллица поддерживается)
FONT_DISPLAY = "Inter Display"


def c(hex_: str) -> ManimColor:
    return ManimColor(hex_)


class P:
    """Палитра: спокойные «тёплые» тона, не кислотные, не детские."""
    # небо и свет
    SKY_TOP = c("#7EC8E3")
    SKY_BOTTOM = c("#DDF1F7")
    SUN = c("#FFD166")
    CLOUD = c("#FFFFFF")

    # земля и грунты (разрез)
    GRASS = c("#7BBF5A")
    GRASS_DARK = c("#5E9E43")
    TOPSOIL = c("#8B5E3C")      # почвенно-растительный слой
    LOAM = c("#B07A4F")         # суглинок
    CLAY = c("#C99A6B")         # глина
    SAND = c("#E8CF8F")         # песок
    GRAVEL = c("#A9A39A")       # щебень
    GROUNDWATER = c("#5DA9E9")

    # материалы
    CONCRETE = c("#B8BCC2")
    CONCRETE_DARK = c("#8E949B")
    REBAR = c("#B5523B")
    BRICK = c("#C8664A")
    AERATED = c("#ECEAE4")      # газобетон
    WOOD = c("#D9A066")
    WOOD_DARK = c("#A8733F")
    ROOF = c("#9A4A3A")
    ROOF_DARK = c("#7A372B")
    INSULATION = c("#F2C94C")   # минвата
    GLASS = c("#BFE3F2")
    METAL = c("#7D8A96")
    PLASTER = c("#F4EDE1")

    # техника
    MACHINE = c("#F2A541")      # фирменный цвет техники студии
    MACHINE_DARK = c("#C97F22")
    TIRE = c("#3B3B3B")

    # графика и потоки
    INK = c("#2B2D42")          # контуры и текст
    INK_SOFT = c("#5C5F77")
    ACCENT = c("#EF476F")       # выделение, указатели
    HEAT = c("#FF7B54")
    COLD = c("#4EA8DE")
    WATER = c("#3A86FF")
    AIR = c("#BDE0FE")
    ELECTRIC = c("#FFD60A")
    OK = c("#06D6A0")
    BAD = c("#E63946")
    PAPER = c("#FFFDF7")        # фон плашек


class S:
    """Толщины линий и прочие размеры (в единицах Manim)."""
    OUTLINE = 2.5               # контур объектов
    OUTLINE_THIN = 1.5
    ARROW = 6
    CORNER = 0.06               # скругление углов
