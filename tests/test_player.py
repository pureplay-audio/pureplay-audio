import numpy as np
import pytest

from pureplay import stretch
from pureplay.gui.player import Player

LONG = 44100


@pytest.fixture
def player():
    t = np.arange(LONG) / 44100
    p = Player({"bass": np.stack([np.full(LONG, 0.25)] * 2).astype(np.float32),
                "drums": np.stack([0.5 * np.sin(2 * np.pi * 100 * t)] * 2).astype(np.float32)})
    p._playing = True  # sin abrir la placa de sonido
    return p


def listen(player, frames, block=500):
    out = np.zeros((frames, 2), np.float32)
    for i in range(0, frames, block):
        player.fill(out[i:i + block])
    return out[:, 0]


def test_sounds_exactly_like_the_song_at_normal_speed(player):
    expected = player.data.sum(axis=0)[:, 0]
    np.testing.assert_allclose(listen(player, 20000)[1000:], expected[1000:20000], atol=1e-6)


def test_volume_changes_without_jumps(player):
    player.set_gains({"bass": 1.0, "drums": 0.0})
    listen(player, 5000)
    player.set_gains({"bass": 0.0, "drums": 0.0})
    change = listen(player, 5000)
    assert change[0] == pytest.approx(0.25) and change[-1] == 0
    assert np.abs(np.diff(change)).max() < 0.001


def test_play_and_pause_fade(player):
    player.set_gains({"bass": 1.0, "drums": 0.0})
    start = listen(player, 2000)
    player.pause()
    end = listen(player, 2000)
    assert np.abs(np.diff(np.concatenate([start, end]))).max() < 0.002
    assert not end[500:].any()


def test_stops_at_the_end(player):
    player.seek(LONG - 1000)
    listen(player, 4000)
    assert not player.playing and player.position == LONG
    assert not listen(player, 1000).any()


def test_loop_stays_inside_and_keeps_time(player):
    player.set_loop((10000, 20000))
    places = []
    for _ in range(100):
        listen(player, 768)
        places.append(player.position)
    assert min(places) >= 10000 and max(places) < 20000
    assert (np.diff(places) < 0).sum() == 100 * 768 // 10000


def test_slowing_down_keeps_the_place(player):
    player.seek(20000)
    player.set_speed(0.5)
    assert player.position == pytest.approx(20000, abs=2)
    listen(player, 7680, 768)
    assert player.position == pytest.approx(20000 + 7680 / 2, abs=stretch.SEARCH)
