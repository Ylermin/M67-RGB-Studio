"""The existing V2 wire protocol; no firmware extensions."""
LED_COUNT = 77
MAX_BRIGHTNESS = 160


class ProtocolError(RuntimeError):
    pass


class CommandRejected(ProtocolError):
    pass


def packet(*data):
    if not 3 <= len(data) <= 32 or any(type(v) is not int or not 0 <= v <= 255 for v in data):
        raise ValueError('HID payload must contain 3–32 bytes')
    return bytes([0, *data] + [0] * (32 - len(data)))


def response(data, request):
    if not data:
        raise ProtocolError('HID timeout — close VIA and reconnect')
    if data[0] == 255:
        raise CommandRejected('Firmware rejected the command (FF)')
    if len(data) != 32 or list(data[:3]) != list(request[:3]):
        raise ProtocolError('Invalid HID response')
    if request[:3] == (8, 0, 18) and data[3] != request[3]:
        raise ProtocolError('Unexpected LED index')
    return list(data)


def colors_valid(colors):
    if not isinstance(colors, list) or len(colors) != LED_COUNT:
        raise ValueError('A profile must contain 77 RGB colors')
    if any(not isinstance(c, list) or len(c) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in c) for c in colors):
        raise ValueError('RGB channels must be integers from 0 to 255')
    return colors


def limited(colors, ceiling, brightness=1):
    colors_valid(colors)
    ceiling = max(0, min(MAX_BRIGHTNESS, int(ceiling)))
    brightness = max(0, min(1, float(brightness)))
    # Preserve hue: the brightest input channel (255) maps to the ceiling.
    return [tuple(round(v * ceiling / 255 * brightness) for v in c) for c in colors]
