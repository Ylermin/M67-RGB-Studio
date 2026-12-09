// SPDX-License-Identifier: GPL-2.0-or-later
// Append to the original XVX default keymap, not the V2 extension.
#include "via.h"
#include <string.h>
#define N RGB_MATRIX_LED_COUNT
static uint8_t live[N][3], pending[N][3], seen[N];
static bool active, collecting;
static uint8_t sequence;
static uint8_t cap(uint8_t v) { return v > 160 ? 160 : v; }
void via_custom_value_command_kb(uint8_t *d, uint8_t len) {
    if (len != 32 || d[1] != 0) goto invalid;
    if (d[0] == 8) {
        if (d[2] == 0x10) { d[3]=3; d[4]=N; d[5]=active; d[6]=1; return; }
        if (d[2] == 0x12 && d[3]<N) { memcpy(d+4,live[d[3]],3); return; }
    }
    if (d[0] != 7) goto invalid;
    switch (d[2]) {
        case 0x11: active=d[3]!=0; collecting=false; if(active) rgb_matrix_enable_noeeprom(); return;
        case 0x12: if(d[3]>=N) goto invalid; for(uint8_t j=0;j<3;j++) live[d[3]][j]=cap(d[4+j]); collecting=false; return;
        case 0x13: for(uint8_t i=0;i<N;i++) for(uint8_t j=0;j<3;j++) live[i][j]=cap(d[3+j]); collecting=false; return;
        case 0x20: sequence=d[3]; memset(seen,0,sizeof(seen)); collecting=true; return;
        case 0x21: {
            uint8_t start=d[4], count=d[5];
            // 6 header bytes + 8*3 = 30 bytes.
            if(!collecting || d[3]!=sequence || !count || count>8 || start>=N || count>N-start) goto invalid;
            for(uint8_t i=0;i<count;i++){ for(uint8_t j=0;j<3;j++) pending[start+i][j]=cap(d[6+3*i+j]); seen[start+i]=1; } return;
        }
        case 0x22: if(!collecting || d[3]!=sequence) goto invalid; for(uint8_t i=0;i<N;i++) if(!seen[i]) goto invalid; memcpy(live,pending,sizeof(live)); collecting=false; return;
    }
invalid: d[0]=0xff;
}
bool rgb_matrix_indicators_user(void) {
    if(!active) return true;
    for(uint8_t i=0;i<N;i++) rgb_matrix_set_color(i,live[i][0],live[i][1],live[i][2]);
    return false;
}
