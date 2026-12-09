// SPDX-License-Identifier: GPL-2.0-or-later
// Append to the original XVX default keymap, not the V2 extension.
#include "via.h"
#include <string.h>
#define N RGB_MATRIX_LED_COUNT
static uint8_t live[N][3], pending[N][3], seen[N];
static bool active, collecting;
static uint8_t effect, rate, bright, reverse, cr, cg, cb;
static uint32_t origin;
static const uint8_t wave[256] = {0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 5, 6, 7, 9, 10, 11, 12, 14, 15, 17, 18, 20, 21, 23, 25, 27, 29, 31, 33, 35, 37, 40, 42, 44, 47, 49, 52, 54, 57, 59, 62, 65, 67, 70, 73, 76, 79, 82, 85, 88, 90, 93, 97, 100, 103, 106, 109, 112, 115, 118, 121, 124, 127, 131, 134, 137, 140, 143, 146, 149, 152, 155, 158, 162, 165, 167, 170, 173, 176, 179, 182, 185, 188, 190, 193, 196, 198, 201, 203, 206, 208, 211, 213, 215, 218, 220, 222, 224, 226, 228, 230, 232, 234, 235, 237, 238, 240, 241, 243, 244, 245, 246, 248, 249, 250, 250, 251, 252, 253, 253, 254, 254, 254, 255, 255, 255, 255, 255, 255, 255, 254, 254, 254, 253, 253, 252, 251, 250, 250, 249, 248, 246, 245, 244, 243, 241, 240, 238, 237, 235, 234, 232, 230, 228, 226, 224, 222, 220, 218, 215, 213, 211, 208, 206, 203, 201, 198, 196, 193, 190, 188, 185, 182, 179, 176, 173, 170, 167, 165, 162, 158, 155, 152, 149, 146, 143, 140, 137, 134, 131, 128, 124, 121, 118, 115, 112, 109, 106, 103, 100, 97, 93, 90, 88, 85, 82, 79, 76, 73, 70, 67, 65, 62, 59, 57, 54, 52, 49, 47, 44, 42, 40, 37, 35, 33, 31, 29, 27, 25, 23, 21, 20, 18, 17, 15, 14, 12, 11, 10, 9, 7, 6, 5, 5, 4, 3, 2, 2, 1, 1, 1, 0, 0, 0};
static uint8_t tri(uint8_t x) { return wave[x]; }
static uint8_t scale(uint8_t a, uint8_t b) { return (uint16_t)a*b/255; }
static void rainbow(uint8_t h, uint8_t v, uint8_t *r, uint8_t *g, uint8_t *b) {
    uint8_t sector=h/43, f=(h%43)*6, q=scale(v,255-f), t=scale(v,f);
    switch(sector){case 0:*r=v;*g=t;*b=0;break;case 1:*r=q;*g=v;*b=0;break;case 2:*r=0;*g=v;*b=t;break;case 3:*r=0;*g=q;*b=v;break;case 4:*r=t;*g=0;*b=v;break;default:*r=v;*g=0;*b=q;break;}
}

static uint8_t sequence;
static uint8_t cap(uint8_t v) { return v > 160 ? 160 : v; }
void via_custom_value_command_kb(uint8_t *d, uint8_t len) {
    if (len != 32 || d[1] != 0) goto invalid;
    if (d[0] == 8) {
        if (d[2] == 0x10) { d[3]=4; d[4]=N; d[5]=active; d[6]=3; return; }
        if (d[2] == 0x12 && d[3]<N) { memcpy(d+4,live[d[3]],3); return; }
    }
    if (d[0] != 7) goto invalid;
    switch (d[2]) {
        case 0x31: effect=0; return;
        case 0x30:
            if(d[3]>8 || d[5]>160 || d[6]>1) goto invalid;
            if(effect!=d[3] || rate!=d[4] || reverse!=d[6]) origin=timer_read32();
            effect=d[3]; rate=d[4]; bright=d[5]; reverse=d[6]; cr=d[7]; cg=d[8]; cb=d[9]; collecting=false;
            if(effect){active=true;rgb_matrix_enable_noeeprom();} return;

        case 0x11: effect=0; active=d[3]!=0; collecting=false; if(active) rgb_matrix_enable_noeeprom(); return;
        case 0x12: if(d[3]>=N) goto invalid; effect=0; for(uint8_t j=0;j<3;j++) live[d[3]][j]=cap(d[4+j]); collecting=false; return;
        case 0x13: effect=0; for(uint8_t i=0;i<N;i++) for(uint8_t j=0;j<3;j++) live[i][j]=cap(d[3+j]); collecting=false; return;
        case 0x20: sequence=d[3]; memset(seen,0,sizeof(seen)); collecting=true; return;
        case 0x21: {
            uint8_t start=d[4], count=d[5];
            // 6 header bytes + 8*3 = 30 bytes.
            if(!collecting || d[3]!=sequence || !count || count>8 || start>=N || count>N-start) goto invalid;
            for(uint8_t i=0;i<count;i++){ for(uint8_t j=0;j<3;j++) pending[start+i][j]=cap(d[6+3*i+j]); seen[start+i]=1; } return;
        }
        case 0x22: if(!collecting || d[3]!=sequence) goto invalid; for(uint8_t i=0;i<N;i++) if(!seen[i]) goto invalid; memcpy(live,pending,sizeof(live)); effect=0; collecting=false; return;
    }
invalid: d[0]=0xff;
}
bool rgb_matrix_indicators_user(void) {
    if(!active) return true;
    if(!effect){for(uint8_t i=0;i<N;i++) rgb_matrix_set_color(i,live[i][0],live[i][1],live[i][2]); return false;}
    uint8_t phase=(uint8_t)((timer_elapsed32(origin)*(uint32_t)(rate+1))/512u);
    if(reverse) phase=(uint8_t)(0-phase);
    for(uint8_t i=0;i<N;i++){
        uint8_t x=g_led_config.point[i].x, y=g_led_config.point[i].y;
        uint8_t h=phase, v=bright, r=0,g=0,b=0;
        switch(effect){
            case 1:h+=i*3;break;
            case 2:h+=x;break;
            case 3:h+=y*4;break;
            case 4:v=scale(bright,tri(phase));r=scale(cr,v);g=scale(cg,v);b=scale(cb,v);break;
            case 5:h=128+tri(x+phase)/3;v=scale(bright,80+tri(y*3+phase)/2);break;
            case 6:h=110+tri(x+y*3+phase)/2;v=scale(bright,60+tri(x-phase)/2);break;
            case 7:h=phase+tri(x+phase)+tri(y*4-phase);break;
            case 8:{uint8_t a=tri(phase);uint8_t dist=x>a?x-a:a-x;v=scale(bright,dist<42?255-dist*6:0);r=scale(cr,v);g=scale(cg,v);b=scale(cb,v);break;}
        }
        if(effect!=4 && effect!=8)rainbow(h,v,&r,&g,&b);
        live[i][0]=r; live[i][1]=g; live[i][2]=b;
        rgb_matrix_set_color(i,r,g,b);
    }
    return false;
}
