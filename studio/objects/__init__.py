"""Библиотека объектов студии. Новые объекты добавляются сюда и переиспользуются между выпусками."""
from .nature import sky, sun, cloud, tree, Ground, DEFAULT_SOIL
from .house import House, HouseSpec
from .machines import Excavator, Bulldozer, MixerTruck, DrillRig, VibroPlate
from .people import Person
from .site import (soil_pile, soil_column, formwork, rebar_mesh, snow_cap, grass_top, tree_top,
                   BatterBoards, house_top)
from .hero import Hero, LOOKS
from .tools import Drill, Bit, gear, concrete_block, room
