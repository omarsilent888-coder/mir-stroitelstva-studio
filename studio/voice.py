"""Автоозвучка текста диктора бесплатным синтезом речи (Microsoft Edge TTS).

    python -m studio voice episodes/ep001_dom [--scene s01 s02] [--voice ru-RU-DmitryNeural] [--rate +18%] [--pitch -2Hz]

Для каждой фразы создаётся audio/<номер>.mp3 — сцена подхватит его автоматически.
Уже записанные файлы не трогаются (замените или удалите файл, чтобы перезаписать; --force — перезаписать все).
Свою запись можно положить на место любого файла: студия просто возьмёт её.
"""
import asyncio
import os
import time
from pathlib import Path

DEFAULT_VOICE = "ru-RU-DmitryNeural"
DEFAULT_RATE = "+18%"
DEFAULT_PITCH = "-2Hz"


def _ssl_env():
    ca = Path.home() / ".ccr" / "ca-bundle.crt"
    if ca.exists() and "SSL_CERT_FILE" not in os.environ:
        os.environ["SSL_CERT_FILE"] = str(ca)


async def _synth(text, out, voice, rate, pitch):
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=proxy)
    await com.save(str(out))


def voice_episode(ep, scenes=None, voice=DEFAULT_VOICE, rate=DEFAULT_RATE, pitch=DEFAULT_PITCH, force=False,
                  retries=6, log=print):
    _ssl_env()
    adir = ep.dir / "audio"
    adir.mkdir(exist_ok=True)
    done = 0
    for sc in ep.scenes:
        if scenes and sc["id"] not in scenes:
            continue
        for b in sc["beats"]:
            out = adir / f"{b['n']}.mp3"
            if out.exists() and not force:
                continue
            for attempt in range(retries):
                try:
                    tmp = out.with_suffix(".part.mp3")
                    asyncio.run(_synth(b["text"], tmp, voice, rate, pitch))
                    if tmp.stat().st_size > 1000:
                        tmp.replace(out)   # файл появляется только целиком
                        break
                except Exception as e:  # сервис иногда сбрасывает запрос — повторяем
                    log(f"  повтор {b['n']}: {type(e).__name__}")
                time.sleep(8 + attempt * 2)
            else:
                raise RuntimeError(f"Не удалось озвучить фразу {b['n']}")
            done += 1
            log(f"[голос] {b['n']} готово")
    log(f"[голос] озвучено фраз: {done}")
