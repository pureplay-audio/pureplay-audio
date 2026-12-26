import numpy as np
import pytest

from pureplay import stretch

RATE = 44100


def song(mono):
    return np.stack([mono, mono], 1).astype(np.float32)[None]


def play(data, speed, onsets=None):
    onsets = stretch.find_onsets(data.sum(axis=0)) if onsets is None else onsets
    return stretch.render(data, onsets, np.ones(1), speed, 0, data.shape[1])[0]


@pytest.mark.parametrize("speed", [0.9, 0.75, 0.5])
def test_chord_keeps_its_pitch(speed):
    t = np.arange(3 * RATE) / RATE
    notes = (55.0, 220.0, 277.0, 330.0)
    out = play(song(sum(0.1 * np.sin(2 * np.pi * f * t) for f in notes)), speed)
    assert len(out) == round(3 * RATE / speed)
    second = out[RATE:2 * RATE]  # un segundo justo: cada casillero es 1 Hz
    power = np.abs(np.fft.rfft(second * np.hanning(RATE))) ** 2
    near = sum(power[int(f) - 4:int(f) + 5].sum() for f in notes)
    assert near / power.sum() > 0.99


@pytest.mark.parametrize("speed", [0.75, 0.5])
def test_hits_stay_on_time_and_are_not_repeated(speed):
    rng = np.random.default_rng(1)
    mono = np.zeros(4 * RATE)
    places = np.arange(RATE // 4, 4 * RATE - 2000, RATE // 4)
    for place in places:
        mono[place:place + 600] = rng.standard_normal(600) * np.exp(-np.arange(600) / 100) * 0.3
    data = song(mono)
    onsets = stretch.find_onsets(data[0])
    assert len(onsets) == len(places) and np.abs(onsets - places).max() <= 256
    out = np.abs(play(data, speed))
    for place in places:
        heard = round(place / speed)
        assert out[heard - 200:heard + 600].max() > 0.2
    silent = np.ones(len(out), bool)
    for place in places:
        silent[round(place / speed) - 400:round(place / speed) + 1000] = False
    assert out[silent].max() < 0.05 * out.max()  # ningún eco entre golpe y golpe


def test_normal_speed_is_untouched():
    data = song(np.random.default_rng(0).standard_normal(RATE) * 0.1)
    np.testing.assert_allclose(play(data, 1.0)[800:], data[0, 800:, 0], atol=1e-6)


def test_time_map_goes_both_ways():
    onsets = np.array([100, 5000, 9000, 9100, 30000])
    time_map = stretch.TimeMap(onsets, 40000, 0.6)
    for frame in (0, 4000, 5000, 9050, 25000, 40000):
        assert time_map.to_source(time_map.to_heard(frame)) == pytest.approx(frame, abs=1e-6)
    assert time_map.length == pytest.approx(40000 / 0.6)
