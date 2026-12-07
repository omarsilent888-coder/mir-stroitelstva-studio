# Мир строительства — студия 2D-анимации

Python 3.11+ · Manim Community 0.22 · ffmpeg.

## Установка
    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt     # на Linux нужны libcairo2-dev, libpango1.0-dev, pkg-config

## Работа с выпуском
    python -m studio script   episodes/ep001_dom             # текст диктора по сценам и битам
    python -m studio render   episodes/ep001_dom             # превью 540p, только изменённые сцены
    python -m studio render   episodes/ep001_dom --scene s02 --final
    python -m studio assemble episodes/ep001_dom --final --music assets/music/track.mp3
    python -m studio frame    episodes/ep001_dom --scene s03 --at 12

## Устройство
- `studio/style.py` — палитра, шрифты, толщины линий (единый стиль всех выпусков).
- `studio/objects/` — библиотека объектов: небо, деревья, грунт в разрезе, параметрический дом по этапам, экскаватор с шарнирами.
- `studio/anim.py` — анимационные механизмы: укладка блоков, послойная сборка, заливка, выемка грунта, взрыв-схема.
- `studio/graphics.py` — плашки, выноски, размерные линии, подсветка, потоки частиц (тепло/вода/воздух/ток).
- `studio/scene.py` — базовая сцена: биты озвучки (`with self.beat(...)`), камера, манифест таймингов.
- `studio/render.py` — рендер сцен параллельно, с кэшем (перерендер только изменённых сцен/аудио).
- `studio/assemble.py` — склейка, расстановка голоса по таймингам, музыка с приглушением под голос, MP4 для YouTube.
- `episodes/<выпуск>/episode.yaml` — сцены, биты, текст диктора, пути к MP3/WAV; `scenes.py` — анимация сцен.

## Озвучка
Положите файл в `episodes/<выпуск>/audio/` и укажите `audio: audio/имя.mp3` у бита.
Длительность бита берётся из файла; при следующем `render` перерисуется только эта сцена.
