import numpy as np
import pytest

from pureplay.gui.player import Player


@pytest.fixture
def player():
    p = Player({"bass": np.full((2, 1000), 0.25, np.float32),
                "drums": np.full((2, 1000), 0.5, np.float32)})
    p._playing = True  # sin abrir la placa de sonido
    return p


def block(player, size=100):
    out = np.full((size, 2), 9, np.float32)
    player.fill(out)
    return out


def test_mixes_and_changes_volume_without_jumps(player):
    np.testing.assert_allclose(block(player), 0.75)
    player.set_gains({"bass": 1.0, "drums": 0.0})
    change = block(player)[:, 0]
    assert change[0] == pytest.approx(0.75) and change[-1] == pytest.approx(0.25)
    assert np.abs(np.diff(change)).max() < 0.01
    np.testing.assert_allclose(block(player), 0.25)


def test_stops_at_the_end_and_fills_with_silence(player):
    player.seek(950)
    out = block(player)
    assert out[49, 0] == pytest.approx(0.75) and not out[50:].any()
    assert not player.playing
    assert not block(player).any()


def test_seek_stays_inside_the_song(player):
    player.seek(-5)
    assert player.position == 0
    player.seek(10**9)
    assert player.position == 1000
