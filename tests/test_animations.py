from pathlib import Path
import pytest
from backend.animations import render
from backend.mapping import load_mapping
from backend.profiles import EFFECTS

MAPPING = load_mapping(Path(__file__).resolve().parents[1] / 'resources' / 'keyboard.json')
BASE = [[120, 200, 80] for _ in range(77)]


@pytest.mark.parametrize('effect', EFFECTS)
def test_effect_frame_valid(effect):
    for t in (0, .1, 1, 100):
        frame = render(effect, t, MAPPING, BASE, level=.5, hits={29: t})
        assert len(frame) == 77
        assert all(len(c) == 3 and all(type(v) is int and 0 <= v <= 255 for v in c) for c in frame)


def test_timeline_interpolates_and_loops():
    black = [[0, 0, 0] for _ in range(77)]
    white = [[200, 100, 50] for _ in range(77)]
    frames = [dict(time=0, colors=black), dict(time=2, colors=white)]
    assert render('timeline', 1, MAPPING, BASE, frames=frames)[0] == [100, 50, 25]
    assert render('timeline', 2, MAPPING, BASE, frames=frames) == black


def test_reactive_fades_without_history():
    first = render('reactive', 1, MAPPING, BASE, hits={29: 1})
    assert sum(first[29]) > 0 and sum(first[33]) == 0
    assert render('reactive', 4, MAPPING, BASE, hits={29: 1}) == [[0, 0, 0] for _ in range(77)]


def test_direction_changes_wave():
    assert render('horizontal', .5, MAPPING, BASE, direction=1) != render('horizontal', .5, MAPPING, BASE, direction=-1)


def test_all_audio_effects_accept_live_bands():
    from backend.animations import AUDIO
    for effect in AUDIO:
        level = .5 if effect == 'music' else [.4,.3,.2]
        assert any(sum(c)>0 for c in render(effect,.5,MAPPING,BASE,level=level)), effect
