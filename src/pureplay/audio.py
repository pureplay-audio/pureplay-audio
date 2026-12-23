"""Lectura y escritura de audio. Todo circula como float32 con forma (canales, muestras)."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

from .errors import AudioError
from .i18n import tr

SAMPLE_RATE = 44100
PEAK_LIMIT = 0.98


def load(path: Path) -> np.ndarray:
    """Lee un audio y lo devuelve estéreo a 44,1 kHz.

    WAV, FLAC, MP3 y OGG se leen sin programas externos. Para el resto
    (M4A, WMA...) hace falta ffmpeg.
    """
    path = Path(path)
    if not path.is_file():
        raise AudioError(tr(f"No existe el archivo: {path}", f"File not found: {path}"))
    try:
        data, rate = sf.read(path, dtype="float32", always_2d=True)
    except sf.LibsndfileError:
        data, rate = _read_with_ffmpeg(path)

    if len(data) == 0:
        raise AudioError(tr(f"El archivo no tiene audio: {path.name}",
                            f"The file has no audio: {path.name}"))
    if not np.isfinite(data).all():
        raise AudioError(tr(f"El archivo tiene muestras inválidas: {path.name}",
                            f"The file contains invalid samples: {path.name}"))

    wav = data.T
    if wav.shape[0] == 1:
        wav = np.repeat(wav, 2, axis=0)
    elif wav.shape[0] > 2:
        raise AudioError(tr(f"{path.name} tiene {wav.shape[0]} canales; se aceptan mono y estéreo.",
                            f"{path.name} has {wav.shape[0]} channels; use mono or stereo."))
    if rate != SAMPLE_RATE:
        import julius  # trae torch, que tarda en cargar
        import torch

        wav = julius.resample_frac(torch.from_numpy(wav.copy()), rate, SAMPLE_RATE).numpy()
    return np.ascontiguousarray(wav, dtype=np.float32)


def _read_with_ffmpeg(path: Path):
    ffmpeg = os.environ.get("PUREPLAY_FFMPEG") or shutil.which("ffmpeg")
    if not ffmpeg:
        raise AudioError(tr(
            f"No se pudo leer {path.name}. Probá con WAV, FLAC, MP3 u OGG.",
            f"Could not read {path.name}. Try WAV, FLAC, MP3 or OGG."))
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "audio.wav"
        result = subprocess.run(
            [ffmpeg, "-v", "error", "-nostdin", "-i", str(path),
             "-map", "0:a:0", "-c:a", "pcm_f32le", str(out)],
            capture_output=True,
        )
        if result.returncode != 0:
            raise AudioError(tr(
                f"No se pudo leer {path.name}: el archivo está dañado o no es audio.",
                f"Could not read {path.name}: it is damaged or not an audio file."))
        return sf.read(out, dtype="float32", always_2d=True)


def save(path: Path, wav: np.ndarray) -> float:
    """Guarda en 24 bits (WAV o FLAC, según la extensión) y devuelve la ganancia aplicada.

    Solo baja el volumen si la mezcla saturaría. Se escribe en un temporal y se
    renombra al final, para no dejar nunca un archivo a medias.
    """
    path = Path(path)
    if path.suffix.lower() not in (".wav", ".flac"):
        raise AudioError(tr("Se puede exportar a .wav o .flac.", "Export to .wav or .flac."))
    peak = float(np.abs(wav).max(initial=0.0))
    gain = PEAK_LIMIT / peak if peak > PEAK_LIMIT else 1.0
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.stem}.parcial{path.suffix}")
    try:
        sf.write(tmp, (wav * gain).T, SAMPLE_RATE, subtype="PCM_24")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return gain
