"""Genera una canción sintética para probar el paquete sin usar música de nadie."""

import sys

import numpy as np
import soundfile as sf

RATE = 44100
t = np.arange(20 * RATE) / RATE
rng = np.random.default_rng(0)
beat = t * 2 % 1
bass_notes = np.array([55.0, 65.4, 73.4, 82.4])[(t / 2).astype(int) % 4]
phase = 2 * np.pi * np.cumsum(bass_notes) / RATE
bass = sum(np.sin(k * phase) / k for k in range(1, 5)) * np.exp(-2 * beat) * 0.25
kick = np.sin(2 * np.pi * 50 * beat / 2) * np.exp(-18 * beat) * 0.5
hat = rng.standard_normal(t.size) * np.exp(-60 * (t * 4 % 1)) * 0.1
chord = sum(np.sin(phase * k) for k in (4, 5, 6)) * 0.05
left, right = bass + kick + hat + chord, bass + kick + hat * 0.6 + chord * 0.7
sf.write(sys.argv[1], np.stack([left, right], 1), RATE)
