"""Reproductor: mezcla las pistas mientras suenan, así cada cambio se oye al instante."""

import threading

import numpy as np

from ..audio import SAMPLE_RATE
from ..errors import AudioError


class Player:
    def __init__(self, stems: dict[str, np.ndarray]):
        self.names = tuple(stems)
        # (pistas, muestras, canales): el orden que necesita la placa de sonido
        self._data = np.stack([s.T for s in stems.values()]).astype(np.float32, copy=False)
        self.frames = self._data.shape[1]
        self._target = np.ones(len(stems), np.float32)
        self._current = self._target.copy()
        self._position = 0
        self._playing = False
        self._lock = threading.Lock()
        self._stream = None

    @property
    def playing(self) -> bool:
        return self._playing

    @property
    def position(self) -> int:
        return self._position

    def set_gains(self, gains: dict[str, float]) -> None:
        self._target = np.array([gains[n] for n in self.names], np.float32)

    def seek(self, frame: int) -> None:
        with self._lock:
            self._position = min(max(int(frame), 0), self.frames)

    def play(self) -> None:
        if self._stream is None:
            import sounddevice as sd

            try:
                self._stream = sd.OutputStream(SAMPLE_RATE, channels=2, dtype="float32",
                                               callback=lambda out, *_: self.fill(out))
                self._stream.start()
            except sd.PortAudioError as error:
                self.close()
                raise AudioError("No se encontró una salida de audio. Conectá parlantes o "
                                 "auriculares y probá de nuevo.") from error
        with self._lock:
            if self._position >= self.frames:
                self._position = 0
        self._playing = True

    def pause(self) -> None:
        self._playing = False

    def close(self) -> None:
        self._playing = False
        if self._stream is not None:
            self._stream.close()
            self._stream = None

    def fill(self, out: np.ndarray) -> None:
        """Escribe el próximo bloque. Lo llama la placa de sonido desde su propio hilo."""
        out.fill(0)
        if not self._playing:
            return
        with self._lock:
            block = self._data[:, self._position:self._position + len(out)]
            count = block.shape[1]
            self._position += count
        target = self._target
        # Pasa del volumen anterior al nuevo de a poco: un salto se oiría como un clic.
        ramp = np.linspace(0, 1, len(out), dtype=np.float32)[:count]
        for i in range(len(block)):
            if self._current[i] or target[i]:
                gain = self._current[i] + (target[i] - self._current[i]) * ramp
                out[:count] += block[i] * gain[:, None]
        np.clip(out, -1, 1, out=out)
        self._current = target
        if count < len(out):
            self._playing = False
