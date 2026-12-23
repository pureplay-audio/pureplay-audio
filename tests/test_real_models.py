import numpy as np
import pytest

from pureplay import models, separator

pytestmark = pytest.mark.model


@pytest.mark.parametrize("model_id", list(models.MODELS))
def test_real_model_puts_a_bass_line_in_the_bass_stem(model_id):
    info = models.get_info(model_id)
    if not (models.models_dir() / info.filename).is_file():
        pytest.skip("modelo no descargado")
    t = np.arange(8 * 44100) / 44100
    notes = np.array([55.0, 65.4, 73.4, 82.4])[(t * 2).astype(int) % 4]
    phase = 2 * np.pi * np.cumsum(notes) / 44100
    line = sum(np.sin(k * phase) / k for k in range(1, 6)) * np.exp(-3 * (t * 2 % 1)) * 0.3
    wav = np.stack([line, line]).astype(np.float32)

    stems = separator.separate(models.load(model_id), wav)
    energy = {name: float((s**2).sum()) for name, s in stems.items()}
    assert max(energy, key=energy.get) == "bass"
    residual = wav - sum(stems.values())
    assert (residual**2).sum() < 0.05 * (wav**2).sum()
