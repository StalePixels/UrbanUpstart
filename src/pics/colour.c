/* The Spectrum's colours. Bright magenta is not 0xE3: that is the colour that
 * the layers do not show. */
#include <arch/zxn.h>
#include "palette/palette.h"
#include "pics/inside.h"

const uint8_t colours[16] = {
    0x00, 0x02, 0xA0, 0xA2, 0x14, 0x16, 0xB4, 0xB6,
    0x00, 0x03, 0xE0, 0xE7, 0x1C, 0x1F, 0xFC, 0xFF
};

void spectrum_palette(void)
{
    uint8_t first = 0;

    do {
        sp_pal_8bit_load(RPC_SELECT_LAYER_2_PALETTE_0, first, colours, 16);
        first += 16;
    } while (first);
}
