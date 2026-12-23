"""Reproductor: mezcla las pistas mientras suenan, así cada cambio se oye al instante."""

import threading

import numpy as np

from ..audio import SAMPLE_RATE
from ..errors import AudioError
from ..i18n import tr
from ..stretch import HOP, Stretcher, find_onsets


class Player:
    def __init__(self, stems: dict[str, np.ndarray]):
        self.names = tuple(stems)
        # (pistas, muestras, canales): el orden que necesita la placa de sonido
        self.data = np.stack([s.T for s in stems.values()]).astype(np.float32, copy=False)
        self.frames = self.data.shape[1]
        self.onsets = find_onsets(self.data.sum(axis=0))
        self.gains = np.ones(len(stems), np.float32)
        self.speed = 1.0
        self._stretcher = Stretcher(self.data, self.onsets)
        self._ready = np.zeros((0, 2), np.float32)  # ya mezclado, falta entregarlo
        self._playing = False
        self._sounding = False
        self._lock = threading.Lock()
        self._stream = None

    @property
    def playing(self) -> bool:
        return self._playing

    @property
    def position(self) -> int:
        return self._stretcher.position

    @property
    def loop(self) -> tuple[int, int] | None:
        return self._stretcher.loop

    def set_gains(self, gains: dict[str, float]) -> None:
        self.gains = np.array([gains[n] for n in self.names], np.float32)

    def set_speed(self, speed: float) -> None:
        with self._lock:
            self.speed = speed
            self._stretcher.set_speed(speed)

    def set_loop(self, loop: tuple[int, int] | None) -> None:
        with self._lock:
            self._stretcher.loop = loop
            if loop and not loop[0] <= self._stretcher.position < loop[1]:
                self._stretcher.seek(loop[0])

    def seek(self, frame: float) -> None:
        with self._lock:
            self._stretcher.seek(int(frame))

    def play(self) -> None:
        if self._stream is None:
            import sounddevice as sd

            try:
                self._stream = sd.OutputStream(SAMPLE_RATE, channels=2, dtype="float32",
                                               callback=lambda out, *_: self.fill(out))
                self._stream.start()
            except sd.PortAudioError as error:
                self.close()
                raise AudioError(tr(
                    "No se encontró una salida de audio. Conectá parlantes o auriculares y "
                    "probá de nuevo.",
                    "No audio output was found. Connect speakers or headphones and try again.",
                )) from error
        start, end = self.loop or (0, self.frames)
        if not start <= self.position < end:
            self.seek(start)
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
        playing = self._playing
        if not playing and not self._sounding:
            out.fill(0)
            return
        with self._lock:
            blocks, count = [self._ready], len(self._ready)
            while count < len(out):
                blocks.append(self._stretcher.next_block(self.gains))
                count += HOP
            finished = self._stretcher.finished
        ready = np.concatenate(blocks)
        np.clip(ready[:len(out)], -1, 1, out=out)
        self._ready = ready[len(out):]
        if playing != self._sounding:  # arrancar o parar de golpe se oiría como un clic
            ramp = np.linspace(0, 1, len(out), dtype=np.float32)[:, None]
            out *= ramp if playing else ramp[::-1]
        self._sounding = playing
        if finished:
            self._playing = False
