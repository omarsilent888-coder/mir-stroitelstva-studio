"""Загрузка выпуска (episode.yaml): сцены, биты, тексты диктора, аудиофайлы."""
import hashlib
import json
import subprocess
from pathlib import Path

import yaml

AUDIO_EXT = {".mp3", ".wav"}

FORMATS = {
    "landscape": (1920, 1080),   # основной, 16:9
    "portrait": (1080, 1920),    # Shorts, 9:16
}


def audio_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def file_hash(path: Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Episode:
    def __init__(self, folder):
        self.dir = Path(folder).resolve()
        self.data = yaml.safe_load((self.dir / "episode.yaml").read_text(encoding="utf-8"))
        self.id = self.data["id"]
        self.title = self.data.get("title", self.id)
        self.scenes_file = self.dir / self.data.get("scenes_file", "scenes.py")
        self.scenes = self.data["scenes"]

    def scene(self, sid):
        for s in self.scenes:
            if s["id"] == sid:
                return s
        raise KeyError(f"Сцена {sid} не найдена в {self.id}")

    def resolve_scene(self, sid):
        """Сцена с подставленными путями и длительностями аудио (для рендера)."""
        s = json.loads(json.dumps(self.scene(sid)))
        for b in s.get("beats", []):
            a = b.get("audio") or self._auto_audio(b)
            if a:
                p = (self.dir / a).resolve()
                if not p.exists():
                    raise FileNotFoundError(f"Нет аудиофайла {p} (сцена {sid}, бит {b['id']})")
                if p.suffix.lower() not in AUDIO_EXT:
                    raise ValueError(f"Поддерживаются только MP3 и WAV: {p}")
                b["audio_abs"] = str(p)
                b["audio_duration"] = audio_duration(p)
                b["audio_hash"] = file_hash(p)
                words = p.with_suffix(".words.json")
                if words.exists():   # время каждого слова (от синтеза речи или ручной разметки)
                    b["words"] = json.loads(words.read_text(encoding="utf-8"))
        return s

    def _auto_audio(self, beat):
        """Ищет audio/<номер фразы>.mp3|wav (например audio/4.2.mp3)."""
        n = beat.get("n")
        if not n:
            return None
        for ext in (".wav", ".mp3", ".WAV", ".MP3"):
            p = self.dir / "audio" / f"{n}{ext}"
            if p.exists():
                return f"audio/{n}{ext}"
        return None

    def full_text(self):
        """Полный текст диктора по сценам — для записи озвучки."""
        lines = []
        for s in self.scenes:
            lines.append(f"## {s['id']} — {s.get('title', '')}")
            for b in s.get("beats", []):
                if b.get("text"):
                    lines.append(f"{b.get('n', b['id'])}. {b['text']}")
            lines.append("")
        return "\n".join(lines)
