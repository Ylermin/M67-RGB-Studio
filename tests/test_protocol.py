import pytest
from backend.protocol import packet, response, limited, ProtocolError


def test_packet_exact_report():
    p = packet(7, 0, 18, 29, 80, 0, 0)
    assert len(p) == 33 and p[:8] == bytes([0, 7, 0, 18, 29, 80, 0, 0])
    assert p[8:] == bytes(25)


@pytest.mark.parametrize('values', [(7, 0), (7, 0, -1), (7, 0, 256), (7, 0, True), tuple(range(33))])
def test_invalid_packet(values):
    with pytest.raises(ValueError):
        packet(*values)


@pytest.mark.parametrize('reply', [[], [255] * 32, [8, 0, 16], [7, 0, 16] + [0] * 29])
def test_bad_ack(reply):
    with pytest.raises(ProtocolError):
        response(reply, (8, 0, 16))


def test_wrong_led_rejected():
    with pytest.raises(ProtocolError):
        response([8, 0, 18, 12] + [0] * 28, (8, 0, 18, 29))


def test_brightness_preserves_ratio_and_limits():
    colors = [[255, 128, 0] for _ in range(77)]
    assert limited(colors, 100)[0] == (100, 50, 0)
    assert limited(colors, 999, 1)[0] == (160, 80, 0)
    assert limited(colors, 100, .5)[0] == (50, 25, 0)
    assert colors[0] == [255, 128, 0]
