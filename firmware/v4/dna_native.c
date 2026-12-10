/* SPDX-License-Identifier: GPL-2.0-or-later
 * Inserted into the M67 RGB Studio V4 extension before the indicator callback.
 * Uses the physical M67 LED coordinates and integer-only blending.
 */
static uint8_t dna_weight(int16_t y, int16_t target) {
    int16_t d = y - target;
    if (d < 0) d = -d;
    return d >= 16 ? 0 : (uint8_t)((16-d)*255/16);
}
static void dna_pixel(uint8_t x, uint8_t y, uint8_t phase, uint8_t brightness,
                      uint8_t *r, uint8_t *g, uint8_t *b) {
    /* 1.5 turns across x=7..217; y=10..61, five physical rows. */
    int16_t xx = (int16_t)x - 7;
    uint8_t angle = (uint8_t)(xx*384L/210 + phase);
    int16_t a = 10 + (uint16_t)tri(angle)*51/255;
    int16_t z = 71-a;
    uint8_t wa = dna_weight(y,a), wz = dna_weight(y,z);
    uint8_t rung = 0;
    if (((x+7)/14)%3 == 1 && y > (a<z?a:z) && y < (a>z?a:z))
        rung = 25;
    /* Normalize overlapping strands rather than overdrive the LED. */
    uint16_t total = (uint16_t)wa + wz + rung;
    if (total < 255) total = 255;
    *r = (uint32_t)brightness*(255u*wz + 100u*rung)/(255u*total);
    *g = (uint32_t)brightness*(234u*wa + 22u*wz + 100u*rung)/(255u*total);
    *b = (uint32_t)brightness*(255u*wa + 141u*wz + 180u*rung)/(255u*total);
}
