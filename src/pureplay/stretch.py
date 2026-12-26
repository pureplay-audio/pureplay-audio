"""Cambio de velocidad sin cambiar el tono, mezclando en vivo.

Es WSOLA: la salida se arma con ventanas cortas de la canción, y cada una se corre unos
milisegundos para que empalme con la anterior. El problema conocido del método es que al
bajar la velocidad repite los golpes, como un flam. Para evitarlo, el mapa de tiempo pasa
cada golpe a velocidad normal y estira solo lo que hay entre golpe y golpe.
"""

import numpy as np

from .errors import Cancelled

HOP = 768  # 17 ms
WINDOW = 2 * HOP
SEARCH = 600  # cubre un período de las notas más graves del bajo
BEFORE = WINDOW + SEARCH  # zona protegida alrededor de cada golpe
AFTER = 512
MIN_SPEED = 0.5


def find_onsets(mix: np.ndarray) -> np.ndarray:
    """Muestras donde empieza cada golpe o nota marcada. `mix` es (muestras, canales)."""
    step = 128
    count = len(mix) // step
    if count < 3:
        return np.zeros(0, int)
    energy = np.square(mix[:count * step]).reshape(count, -1).mean(axis=1)
    level = np.log10(energy + 1e-7 + 1e-4 * energy.max())
    # Compara con lo que venía sonando en los 12 ms anteriores
    past = np.max([np.roll(level, k) for k in range(1, 5)], axis=0)
    rise = level - past
    rise[:4] = 0
    peaks = np.flatnonzero((rise > 0.15) & (rise >= np.roll(rise, 1)) & (rise > np.roll(rise, -1)))
    # Si dos golpes están tan juntos que no se puede proteger a ambos, gana el más fuerte.
    distance = (BEFORE + AFTER) * 5 // 4 // step
    taken = np.zeros(count + 2 * distance, bool)
    chosen = []
    for peak in peaks[np.argsort(-rise[peaks], kind="stable")]:
        if not taken[peak + distance]:
            chosen.append(peak)
            taken[peak:peak + 2 * distance + 1] = True
    return np.sort(np.array(chosen, int)) * step


class TimeMap:
    """Relación entre el tiempo de la canción y el tiempo en que se la escucha."""

    def __init__(self, onsets: np.ndarray, frames: int, speed: float):
        source, heard = [0.0], [0.0]
        if speed < 1:
            for onset in onsets:
                start, end = onset - BEFORE, min(onset + AFTER, frames)
                # El golpe suena exactamente en onset / speed: el ritmo no se mueve.
                start_heard = onset / speed - (onset - start)
                if start <= source[-1] or start_heard < heard[-1]:
                    continue  # sin lugar para estirar antes del golpe
                source += [start, end]
                heard += [start_heard, start_heard + end - start]
        source.append(float(frames))
        heard.append(max(frames / speed, heard[-1]))
        self._source, self._heard = np.array(source), np.array(heard)
        self.length = self._heard[-1]

    def to_heard(self, frame: float) -> float:
        return float(np.interp(frame, self._source, self._heard))

    def to_source(self, time: float) -> float:
        return float(np.interp(time, self._heard, self._source))


class Stretcher:
    """Entrega la mezcla de a HOP muestras. `data` es (pistas, muestras, canales)."""

    def __init__(self, data: np.ndarray, onsets: np.ndarray, speed: float = 1.0):
        self._data = data
        self._onsets = onsets
        self.frames = data.shape[1]
        self._fade = (0.5 - 0.5 * np.cos(np.pi * (np.arange(HOP) + 0.5) / HOP))
        self._fade = self._fade.astype(np.float32)[:, None]
        self._tail = np.zeros((HOP, data.shape[2]), np.float32)
        self._next = None  # dónde seguiría la última ventana si no se estirara nada
        self._time = 0.0
        self.loop: tuple[int, int] | None = None
        self.map = TimeMap(onsets, self.frames, speed)

    @property
    def position(self) -> int:
        """Muestra de la canción que está sonando."""
        return min(round(self.map.to_source(self._time)), self.frames)

    @property
    def finished(self) -> bool:
        return self._time >= self.map.length

    def set_speed(self, speed: float) -> None:
        position = self.position
        self.map = TimeMap(self._onsets, self.frames, speed)
        self._time = self.map.to_heard(position)

    def seek(self, frame: int) -> None:
        self._time = self.map.to_heard(min(max(frame, 0), self.frames))
        self._next = None

    def _mix(self, start: int, length: int, gains: np.ndarray) -> np.ndarray:
        """Mezcla un tramo; fuera de la canción hay silencio."""
        out = np.zeros((length, self._data.shape[2]), np.float32)
        a, b = max(start, 0), min(start + length, self.frames)
        if a < b:
            for stem, gain in zip(self._data, gains):
                if gain:
                    out[a - start:b - start] += stem[a:b] * gain
        return out

    def _choose_start(self, ideal: int, gains: np.ndarray) -> int:
        if self._next is None:
            return ideal  # recién se saltó acá: hay que empezar justo en este punto
        ahead = self.map.to_source(self._time + HOP) - self.map.to_source(self._time)
        if abs(self._next - ideal) <= SEARCH and ahead > HOP - 1:
            return self._next  # velocidad normal: se copia tal cual
        wanted = self._mix(self._next, HOP, gains).sum(axis=1)
        region = self._mix(ideal - SEARCH, 2 * SEARCH + HOP, gains).sum(axis=1)
        match = np.correlate(region, wanted, "valid")
        power = np.concatenate(([0.0], np.cumsum(np.square(region, dtype=np.float64))))
        power = power[HOP:] - power[:-HOP]
        return ideal - SEARCH + int(np.argmax(match / np.sqrt(power + 1e-6)))

    def next_block(self, gains: np.ndarray) -> np.ndarray:
        start = self._choose_start(round(self.map.to_source(self._time)), gains)
        window = self._mix(start, WINDOW, gains)
        out = self._tail + window[:HOP] * self._fade
        self._tail = window[HOP:] * self._fade[::-1]
        self._next = start + HOP
        self._time += HOP
        if self.loop:
            begin, end = (self.map.to_heard(f) for f in self.loop)
            if self._time >= end > begin:
                self._time = begin + (self._time - end) % (end - begin)
                self._next = None
        return out


def render(data, onsets, gains, speed, start, end, on_progress=None, should_cancel=None):
    """Mezcla un tramo completo a otra velocidad, para exportarlo. Devuelve (canales, muestras)."""
    stretcher = Stretcher(data, onsets, speed)
    stretcher.seek(start)
    length = round(stretcher.map.to_heard(end) - stretcher.map.to_heard(start))
    blocks = []
    count = -(-length // HOP)
    for i in range(count):
        if i % 200 == 0:
            if should_cancel and should_cancel():
                raise Cancelled("")
            if on_progress:
                on_progress(i / count)
        blocks.append(stretcher.next_block(gains))
    return np.concatenate(blocks)[:length].T


