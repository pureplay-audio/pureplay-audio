"""Separación con Demucs: misma entrada, misma salida."""

import math
from collections.abc import Callable

import numpy as np

from .errors import Cancelled

OVERLAP = 0.25


def separate(
    model,
    wav: np.ndarray,
    on_progress: Callable[[float], None] | None = None,
    should_cancel: Callable[[], bool] | None = None,
) -> dict[str, np.ndarray]:
    """Devuelve cada pista como (2, muestras), con el mismo largo que la entrada."""
    import torch  # tarda en cargar: se hace acá para que la ventana abra rápido
    from demucs.apply import apply_model

    mix = torch.from_numpy(wav)
    # Demucs se usa con la entrada normalizada, igual que en su propia API.
    ref = mix.mean(0)
    mean, std = ref.mean(), ref.std(correction=0) + 1e-8

    stride = int((1 - OVERLAP) * int(model.samplerate * model.segment))
    total = math.ceil(wav.shape[1] / stride)
    done = 0

    def callback(event):
        nonlocal done
        if should_cancel and should_cancel():
            raise Cancelled("Separación cancelada.")
        if event["state"] == "end":
            done += 1
            if on_progress:
                on_progress(min(done / total, 1.0))

    with torch.inference_mode():
        out = apply_model(
            model,
            ((mix - mean) / std)[None],
            shifts=0,  # el desplazamiento aleatorio haría distinta cada corrida
            overlap=OVERLAP,
            device="cpu",
            callback=callback,
        )[0]
        out = out * std + mean
    return {name: out[i].numpy() for i, name in enumerate(model.sources)}
