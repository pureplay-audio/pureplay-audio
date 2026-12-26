import numpy as np
import pytest

from pureplay import models, profiles
from pureplay.errors import MixError
from pureplay.mixer import Mix, render

FOUR = models.MODELS["htdemucs"].stems
SIX = models.MODELS["htdemucs_6s"].stems


def stems(names):
    return {n: np.full((2, 4), 2.0**i, np.float32) for i, n in enumerate(names)}


def heard(names, mix):
    return {n for n, g in mix.gains(names).items() if g}


def test_everything_sounds_by_default():
    assert render(stems(FOUR), Mix())[0, 0] == 1 + 2 + 4 + 8


def test_mute_any_combination_and_lower_volume():
    mix = Mix(volume={"other": 0.25}, muted={"vocals", "bass"})
    assert render(stems(FOUR), mix)[0, 0] == 1 + 0.25 * 4


def test_mute_wins_over_solo():
    assert heard(FOUR, Mix(solo={"bass", "drums"}, muted={"bass"})) == {"drums"}


def test_render_does_not_touch_the_stems():
    original = stems(FOUR)
    render(original, Mix(volume={"drums": 0.5}))
    assert original["drums"][0, 0] == 1


@pytest.mark.parametrize("mix", [Mix(muted={"guitar"}), Mix(volume={"bass": 9}),
                                 Mix(volume={"bass": float("nan")})])
def test_invalid_mix_is_rejected(mix):
    with pytest.raises(MixError):
        mix.gains(FOUR)


def test_v1_profiles_keep_their_meaning():
    everything = set(FOUR)
    for name in FOUR:
        profile = profiles.get(name)
        assert heard(FOUR, profile.mix(profiles.ONLY)) == {name}
        assert heard(FOUR, profile.mix(profiles.PLAYALONG)) == everything - {name}
    assert heard(FOUR, profiles.get("groove").mix()) == {"drums", "bass"}
    assert heard(FOUR, profiles.get("karaoke").mix()) == everything - {"vocals"}


def test_profiles_depend_on_the_model():
    four = {p.id for p in profiles.available(FOUR)}
    assert four == {"vocals", "bass", "drums", "other", "groove", "karaoke"}
    assert {p.id for p in profiles.available(SIX)} == four | {"guitar", "piano", "trio"}
    assert heard(SIX, profiles.get("karaoke").mix()) == set(SIX) - {"vocals"}
