"""Mezcla de pistas: volumen, silenciar y solo. No depende de Demucs."""

from collections.abc import Iterable
from dataclasses import dataclass, field

import numpy as np

from .errors import MixError

MAX_GAIN = 2.0


@dataclass
class Mix:
    """Estado de la consola. Una pista sin volumen indicado suena a 1.0."""

    volume: dict[str, float] = field(default_factory=dict)
    muted: set[str] = field(default_factory=set)
    solo: set[str] = field(default_factory=set)

    def gains(self, stems: Iterable[str]) -> dict[str, float]:
        """Ganancia real de cada pista. Silenciar le gana a solo."""
        stems = tuple(stems)
        if unknown := (set(self.volume) | self.muted | self.solo) - set(stems):
            raise MixError(
                f"Esta canción no tiene la pista: {', '.join(sorted(unknown))}. "
                f"Tiene: {', '.join(stems)}."
            )
        for name, value in self.volume.items():
            if not 0.0 <= value <= MAX_GAIN:
                raise MixError(f"El volumen de {name} tiene que estar entre 0 y {MAX_GAIN:g}.")
        return {
            s: 0.0 if s in self.muted or (self.solo and s not in self.solo)
            else self.volume.get(s, 1.0)
            for s in stems
        }


def render(stems: dict[str, np.ndarray], mix: Mix) -> np.ndarray:
    """Suma las pistas según la mezcla."""
    out = np.zeros_like(next(iter(stems.values())))
    for name, gain in mix.gains(stems).items():
        if gain:
            out += stems[name] * gain
    return out
