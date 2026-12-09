import json


ROWS = [
    ['Esc', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', 'Backspace', 'Del'],
    ['Tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', '\\', 'PgUp'],
    ['Caps', 'A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', "'", 'Enter', None, 'PgDn'],
    ['Shift', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', 'Shift', None, '↑', 'End'],
    ['Ctrl', 'Win', 'Alt', None, None, 'Space', None, None, None, None, 'Alt', 'Fn', '←', '↓', '→'],
]


def load_mapping(path):
    raw = json.loads(path.read_text(encoding='utf-8'))
    layout = {tuple(k['matrix']): k for k in raw['layouts']['LAYOUT']['layout']}
    result = []
    for i, led in enumerate(raw['rgb_matrix']['layout']):
        matrix = led.get('matrix')
        key = layout.get(tuple(matrix)) if matrix else None
        if matrix and key is None:
            raise ValueError(f'No physical key for LED {i}')
        result.append(dict(index=i, extra=key is None, matrix=matrix,
                           label=ROWS[matrix[0]][matrix[1]] if key else f'{i:02}',
                           x=key['x'] if key else led['x'] / 14,
                           y=key['y'] if key else led['y'] / 13,
                           w=key.get('w', 1) if key else .25,
                           px=led['x'], py=led['y']))
    if len(result) != 77 or sum(not k['extra'] for k in result) != 67:
        raise ValueError('Unexpected M67 layout')
    return result
