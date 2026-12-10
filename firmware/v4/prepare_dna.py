"""Prepare a NEW keymap from the M67 RGB Studio V4 source. No flash."""
import argparse
from pathlib import Path

def patch(source, dna):
    replacements = [
        ('d[6]=3; return;', 'd[6]=3; d[7]=0xD9; return;'),
        ('if(d[3]>8 ||', 'if(d[3]>9 ||'),
        ('bool rgb_matrix_indicators_user(void) {', dna+'\n\nbool rgb_matrix_indicators_user(void) {'),
        ('case 8:{uint8_t a=', 'case 9:dna_pixel(x,y,phase,bright,&r,&g,&b);break;\n            case 8:{uint8_t a='),
        ('if(effect!=4 && effect!=8)rainbow', 'if(effect!=4 && effect!=8 && effect!=9)rainbow'),
    ]
    for old,new in replacements:
        if source.count(old)!=1:
            raise ValueError(f'Unexpected V4 source; expected exactly one: {old}')
        source=source.replace(old,new,1)
    return source

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True, type=Path, help='M67 RGB Studio source directory')
    p.add_argument('--qmk', type=Path, default=Path.home()/'qmk_firmware_master')
    a=p.parse_args()
    root=a.qmk/'keyboards/xvx/m67/keymaps'
    default=root/'default/keymap.c'
    dest=root/'rgb_v4_dna'
    if dest.exists(): p.error(f'{dest} already exists; move it before rebuilding')
    if not default.is_file(): p.error(f'Missing XVX default keymap: {default}')
    extension=(a.repo/'firmware/v4/extension.c').read_text(encoding='utf-8')
    base=default.read_text(encoding='utf-8')
    if 'via_custom_value_command_kb' in base or 'rgb_matrix_indicators_user' in base:
        p.error('Default keymap already defines a conflicting callback; manual review required')
    merged=patch(extension, Path(__file__).with_name('dna_native.c').read_text())
    dest.mkdir()
    (dest/'keymap.c').write_text(base+'\n'+merged,encoding='utf-8')
    (dest/'rules.mk').write_text('VIA_ENABLE = yes\n',encoding='utf-8')
    (dest/'config.h').write_text('#pragma once\n#undef RGB_MATRIX_LED_FLUSH_LIMIT\n#define RGB_MATRIX_LED_FLUSH_LIMIT 4\n',encoding='utf-8')
    print(f'Prepared {dest}. No flash performed.')
if __name__=='__main__': main()
