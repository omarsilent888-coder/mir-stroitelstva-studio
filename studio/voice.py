"""Автоозвучка текста диктора бесплатным синтезом речи (Microsoft Edge TTS).

    python -m studio voice episodes/ep001_dom [--scene s01 s02] [--voice ru-RU-DmitryNeural] [--rate +18%] [--pitch -2Hz] [--force]

Как улучшается подача по сравнению с «прочитать весь абзац разом»:
  * каждое предложение синтезируется отдельно — интонация не «съезжает» к концу
    длинной фразы, вопрос звучит как вопрос;
  * между предложениями ставятся свои паузы (после вопроса и восклицания — длиннее);
  * голос обрабатывается: срез гула, лёгкий подъём разборчивости 2–5 кГц,
    мягкая компрессия — речь звучит чётче и ровнее по громкости;
  * сохраняется время каждого слова (audio/<номер>.words.json) — по нему сцены
    привязывают события в кадре к нужному слову диктора.

Уже записанные файлы не трогаются (--force — перезаписать). Свою запись можно положить
на место любого файла: студия возьмёт её (без .words.json синхронизация пойдёт по оценке).
"""
import asyncio
import json
import os
import re
import subprocess
import time
from pathlib import Path

import numpy as np

DEFAULT_VOICE = "ru-RU-DmitryNeural"
DEFAULT_RATE = "+18%"
DEFAULT_PITCH = "-2Hz"
SR = 48000
PAUSE = {".": 0.30, "!": 0.34, "?": 0.40, "…": 0.45, ":": 0.22, ";": 0.22}
VOICE_FX = ("highpass=f=75,"
            "equalizer=f=250:t=q:w=1.2:g=-2,"        # убрать «бубнение»
            "equalizer=f=3200:t=q:w=1.0:g=3,"        # разборчивость согласных
            "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2")


def _ssl_env():
    ca = Path.home() / ".ccr" / "ca-bundle.crt"
    if ca.exists() and "SSL_CERT_FILE" not in os.environ:
        os.environ["SSL_CERT_FILE"] = str(ca)


def split_sentences(text):
    """Делит текст на предложения, сохраняя знак в конце."""
    parts = re.findall(r"[^.!?…]+(?:[.!?…]+|$)", text.strip())
    return [p.strip() for p in parts if p.strip()]


async def _synth(text, voice, rate, pitch):
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=proxy, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in com.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append({"w": ch["text"], "t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7})
    return bytes(audio), words


def _decode(mp3_bytes):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"],
                       input=mp3_bytes, capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def _edges(x, thr=0.01, win=480):
    """Индексы начала и конца речи (по огибающей)."""
    n = len(x) // win
    if n == 0:
        return 0, len(x)
    env = np.abs(x[:n * win]).reshape(n, win).max(axis=1)
    on = np.where(env > thr)[0]
    if len(on) == 0:
        return 0, len(x)
    return max(0, on[0] * win - win), min(len(x), (on[-1] + 2) * win)


def _local_rate(x, ws, rate, pitch):
    """Темп и высота голоса своими силами: rate «+18%» -> ускорение 1.18, pitch «-2Hz» -> ~-2% по высоте."""
    k = 1 + float(str(rate).strip("%") or 0) / 100
    hz = float(str(pitch).replace("Hz", "") or 0)
    p = 1 + hz / 110.0                       # средняя высота мужского голоса ≈ 110 Гц
    af = f"asetrate={int(SR * p)},aresample={SR},atempo={k / p ** 2:.4f}"   # asetrate+aresample здесь замедляют в p² раз (проверено)
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0", "-af", af,
                        "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(r.stdout, dtype=np.float32)
    return y, [{"w": w["w"], "t": w["t"] / k, "d": w["d"] / k} for w in ws]


def synth_beat(text, voice, rate, pitch, retries=14, log=print):
    """Синтез фразы по предложениям. Возвращает (сигнал float32, слова с временем)."""
    lead = 0.06
    chunks, words, t = [np.zeros(int(SR * lead), dtype=np.float32)], [], lead
    for sent in split_sentences(text):
        for attempt in range(retries):
            # сервис часто сбрасывает запросы с rate/pitch, а без них отвечает охотнее:
            # каждую вторую попытку просим обычный темп и ускоряем сами (ffmpeg), результат тот же
            plain = attempt % 2 == 1 and (rate not in ("+0%", None) or pitch not in ("+0Hz", None))
            try:
                if plain:
                    mp3, ws = asyncio.run(asyncio.wait_for(_synth(sent, voice, "+0%", "+0Hz"), 40))
                else:
                    mp3, ws = asyncio.run(asyncio.wait_for(_synth(sent, voice, rate, pitch), 40))   # сервис иногда «зависает»
                if len(mp3) > 1000:
                    break
            except Exception as e:   # сервис иногда сбрасывает запрос — повторяем
                log(f"  повтор: {type(e).__name__}")
            time.sleep(min(60, 6 + attempt * 4))
        else:
            raise RuntimeError(f"Не удалось озвучить: {sent}")
        x = _decode(mp3)
        if plain:
            x, ws = _local_rate(x, ws, rate, pitch)
        a, b = _edges(x)
        seg = x[a:b]
        for w in ws:
            words.append({"w": w["w"], "t": round(max(0.0, float(t + w["t"] - a / SR)), 3), "d": round(float(w["d"]), 3)})
        chunks.append(seg)
        t += len(seg) / SR
        pause = PAUSE.get(sent[-1], 0.25)
        chunks.append(np.zeros(int(SR * pause), dtype=np.float32))
        t += pause
    return np.concatenate(chunks), words


def _write_mp3(x, out):
    tmp = out.with_suffix(".part.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
                    "-af", VOICE_FX, "-c:a", "libmp3lame", "-b:a", "192k", str(tmp)],
                   input=x.astype(np.float32).tobytes(), check=True)
    tmp.replace(out)   # файл появляется только целиком


def voice_episode(ep, scenes=None, voice=DEFAULT_VOICE, rate=DEFAULT_RATE, pitch=DEFAULT_PITCH, force=False, log=print):
    _ssl_env()
    adir = ep.dir / "audio"
    adir.mkdir(exist_ok=True)
    for p in adir.glob("*.part.mp3"):
        p.unlink()
    done = 0
    for sc in ep.scenes:
        if scenes and sc["id"] not in scenes:
            continue
        for b in sc["beats"]:
            out = adir / f"{b['n']}.mp3"
            if out.exists() and not force:
                continue
            say = b.get("say") or b["text"]          # say — вариант текста только для синтеза (ударения, паузы)
            x, words = synth_beat(say, voice, rate, pitch, log=log)
            _write_mp3(x, out)
            out.with_suffix(".words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
            done += 1
            log(f"[голос] {b['n']} готово ({len(x) / SR:.1f} с, слов {len(words)})", flush=True) if log is print else \
                log(f"[голос] {b['n']} готово ({len(x) / SR:.1f} с, слов {len(words)})")
    log(f"[голос] озвучено фраз: {done}")
