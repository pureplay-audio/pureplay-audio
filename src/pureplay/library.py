"""Biblioteca de canciones separadas: cada canción se procesa una sola vez por modelo."""

import hashlib
import json
import os
import shutil
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from . import audio, models, separator, system
from .errors import AudioError
from .i18n import tr

# Subirlo cuando cambie el resultado de la separación, para no reutilizar pistas viejas.
FORMAT = 1


@dataclass(frozen=True)
class Song:
    """Una canción ya separada."""

    folder: Path
    title: str
    model_id: str
    frames: int
    scale: float
    stem_names: tuple[str, ...]
    seconds: float | None = None  # lo que tardó en separarse, y la memoria que usó
    memory: int | None = None

    @property
    def duration(self) -> float:
        return self.frames / audio.SAMPLE_RATE

    def load_stems(self) -> dict[str, np.ndarray]:
        stems = {}
        for name in self.stem_names:
            data, _ = sf.read(self.folder / f"{name}.flac", dtype="float32", always_2d=True)
            stems[name] = data.T * self.scale
        return stems


class Library:
    def __init__(self, root: Path):
        self.root = Path(root)

    def find(self, path: Path, model_id: str) -> Song | None:
        """La canción ya separada, o None si falta o quedó incompleta."""
        return self._open(self._folder(path, model_id))

    def get(
        self,
        path: Path,
        model_id: str,
        on_progress: Callable[[float], None] | None = None,
        should_cancel: Callable[[], bool] | None = None,
    ) -> Song:
        """Devuelve la canción separada; solo procesa si todavía no estaba."""
        path = Path(path)
        models.get_info(model_id)
        if not path.is_file():
            raise AudioError(tr(f"No existe el archivo: {path}", f"File not found: {path}"))
        folder = self._folder(path, model_id)
        if song := self._open(folder):
            return song
        start = time.monotonic()
        wav = audio.load(path)
        stems = separator.separate(models.load(model_id), wav, on_progress, should_cancel)
        self._write(folder, path.stem, model_id, stems, time.monotonic() - start)
        return self._open(folder)

    def _folder(self, path: Path, model_id: str) -> Path:
        with open(path, "rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        return self.root / f"{digest[:24]}-{model_id}-v{FORMAT}"

    def _open(self, folder: Path) -> Song | None:
        try:
            meta = json.loads((folder / "cancion.json").read_text("utf-8"))
            song = Song(folder, meta["title"], meta["model"], meta["frames"],
                        meta["scale"], tuple(meta["stems"]),
                        meta.get("seconds"), meta.get("memory"))
            for name in song.stem_names:
                if sf.info(folder / f"{name}.flac").frames != song.frames:
                    return None
            return song
        except (OSError, ValueError, KeyError, sf.LibsndfileError):
            return None

    def _write(self, folder: Path, title: str, model_id: str, stems: dict,
               seconds: float) -> None:
        # Una pista sola puede pasar de 1.0 aunque la canción no; se guarda escalada.
        scale = max(1.0, *(float(np.abs(s).max(initial=0.0)) for s in stems.values()))
        self.root.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(prefix=".parcial-", dir=self.root))
        try:
            for name, wav in stems.items():
                sf.write(tmp / f"{name}.flac", (wav / scale).T, audio.SAMPLE_RATE, subtype="PCM_24")
            meta = {"title": title, "model": model_id, "scale": scale, "stems": list(stems),
                    "frames": next(iter(stems.values())).shape[1],
                    "seconds": round(seconds, 1), "memory": system.peak_memory()}
            (tmp / "cancion.json").write_text(json.dumps(meta, ensure_ascii=False), "utf-8")
            if folder.exists():  # resto dañado que _open ya descartó
                shutil.rmtree(folder)
            os.replace(tmp, folder)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
