import os
import socket

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
import torch  # noqa: E402
from demucs.htdemucs import HTDemucs  # noqa: E402

from pureplay import i18n, models  # noqa: E402


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """El motor no puede abrir conexiones: cualquier intento hace fallar la prueba."""

    def refuse(*args, **kwargs):
        raise AssertionError("El motor intentó usar la red")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


@pytest.fixture(autouse=True)
def spanish():
    i18n.set_language("es")


@pytest.fixture
def song_wav():
    """Cuatro segundos de estéreo con contenido distinto en cada canal."""
    t = np.arange(4 * 44100) / 44100
    rng = np.random.default_rng(0)
    left = 0.4 * np.sin(2 * np.pi * 110 * t) + 0.05 * rng.standard_normal(t.size)
    right = 0.3 * np.sin(2 * np.pi * 440 * t)
    return np.stack([left, right]).astype(np.float32)


@pytest.fixture
def tiny_model(monkeypatch):
    """Un HTDemucs real pero chico y sin entrenar: prueba el recorrido, no la calidad."""
    torch.manual_seed(0)
    model = HTDemucs(list(models.MODELS["htdemucs"].stems), channels=8, t_layers=1,
                     bottom_channels=0, t_heads=4, segment=1.5).eval()
    monkeypatch.setattr(models, "load", lambda model_id: model)
    return model
