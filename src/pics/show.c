/* Which picture is on the screen, and in which mode. */
#include <arch/zxn.h>
#include "layer2/layer2.h"
#include "pics/inside.h"

static uint8_t want_enhanced = 1;   /* the mode: 0 is original */
static uint8_t current;             /* the location shown, 0 for none */
uint8_t enhanced, converted;

/* Layer 2 is hidden, in 256x192 mode, with only its top `lines` lines in the
 * clip window. */
void layer_open(uint8_t lines)
{
    sp_l2_hide();
    sp_l2_bank_set(L2_BANK);
    sp_l2_mode_set(SP_L2_MODE_256, 0);
    sp_l2_256_clip_set(0, 255, 0, lines - 1);
}

static void *show(uint8_t location)
{
    uint16_t place;
    uint8_t border;

    if (location == 0 || location > LOCATIONS)
        return 0;
    place = stream_find(location);
    if (!place)
        return 0;
    current = location;
    window_open();
    converted = 0;
    enhanced = want_enhanced;
    if (enhanced)
        file_load(location, 3);
    layer_open(PIC_LINES);
    if (enhanced) {
        file_unpack(3);
        file_palette();
        border = stream_border(place);
    } else {
        spectrum_palette();
        sp_l2_256_rect_fill(0, 0, 0, PIC_LINES, 7);
        sp_l2_show();               /* the drawing is seen */
        border = stream_draw(place);
    }
    sp_l2_show();
    window_close();
    ZXN_WRITE_REG(REG_FALLBACK_COLOR, border);
    return 0;
}

void *show_location(uint8_t location)
{
    return show(location);
}

void *show_toggle(void)
{
    want_enhanced ^= 1;
    return show(current);
}
