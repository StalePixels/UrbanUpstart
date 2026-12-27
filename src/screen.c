/* The tilemap: 40 x 32 cells in text mode, with the original's 32 x 24 screen
 * in the middle. */
#include <string.h>
#include <arch/zxn.h>
#include <z80.h>

#include "mem/mem.h"
#include "tilemap/tilemap.h"
#include "palette/palette.h"
#include "uu.h"

#define WHITE   0xB6            /* the Spectrum's colours without BRIGHT */
#define CLEAR   0xE3            /* the global transparent colour */

/* Paper and ink of each A_ attribute. */
static const uint8_t pairs[] = {
    CLEAR, CLEAR,
    WHITE, 0x00,
    WHITE, 0xA0,
    WHITE, 0x02,
    WHITE, 0xE7,
    0x00, 0xFF,
    0xA0, WHITE
};

void screen_font(void)
{
    uint8_t *p = SP_PTR(TMAP_DEFS + T_BLOCKS * 8);
    uint8_t n, y, bits, line;

    sp_font_rom_copy(SP_PTR(TMAP_DEFS));
    /* Bits 0 to 3 of a block graphic: top right, top left, bottom right,
     * bottom left. */
    for (n = 0; n != 16; ++n) {
        bits = n;
        for (y = 0; y != 8; ++y) {
            if (y == 4)
                bits >>= 2;
            line = 0;
            if (bits & 1)
                line = 0x0F;
            if (bits & 2)
                line |= 0xF0;
            *p++ = line;
        }
    }
}

void screen_fill(uint8_t first, uint8_t rows, uint8_t attr)
{
    while (rows--)
        sp_tmap_blank(ROW(first++), COL(0), COLS, ' ', attr);
}

void screen_text(uint8_t row, uint8_t col, const char *s, uint8_t attr)
{
    sp_tmap_text(ROW(row), COL(col), s, attr);
}

void screen_init(void)
{
    uint8_t row;

    ZXN_WRITE_REG(REG_ULA_CONTROL, 0x80);               /* the ULA screen off */
    ZXN_WRITE_REG(REG_FALLBACK_COLOR, WHITE);
    ZXN_WRITE_REG(REG_GLOBAL_TRANSPARENCY_COLOR, CLEAR);
    ZXN_WRITE_REG(REG_SPRITE_LAYER_SYSTEM, RSLS_LAYER_PRIORITY_USL);
    sp_pal_8bit_load(RPC_SELECT_TILEMAP_PALETTE_0, 0, pairs, sizeof(pairs));
    screen_font();
    sp_tmap_setup(SP_PTR(TMAP_MAP), TMAP_MAP >> 8, TMAP_DEFS >> 8, 0,
                  RTC_ACTIVATE_TEXT_MODE);
    for (row = 0; row != SP_TMAP_ROWS; ++row)
        sp_tmap_blank(row, 0, 40, ' ', A_CLEAR);
    ZXN_WRITE_REG(REG_TILEMAP_CONTROL, RTC_ENABLE_TILEMAP | RTC_ACTIVATE_TEXT_MODE);
}
