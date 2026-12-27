/* The recolouring of death, arrest and take-off, one character row or the
 * whole picture at a time. An enhanced picture is first turned into pixels
 * that are their own RRRGGGBB colour, so that any new colour has a value. */
#include <arch/zxn.h>
#include "mem/mem.h"
#include "palette/palette.h"
#include "pics/pics.h"
#include "pics/inside.h"

#define MAP_P   SP_PTR(MAP)

/* What the crash XORs into the attributes of rows 0 to 4. Rows 5 to 8 have
 * those of rows 3 to 0. */
static const uint8_t bands[PIC_ROWS / 2 + 1] = { 0x2A, 0x35, 0x17, 0x0B, 0x3D };

static uint8_t is_paper(uint8_t pixel) __z88dk_fastcall
{
    pixel &= CLASS;
    return pixel == PAPER || pixel == MARK;
}

/* All three colour parts of a Spectrum colour, 0 to 7, that are on. */
static uint8_t parts(uint8_t colour) __z88dk_fastcall
{
    uint8_t v = 0;

    if (colour & 2)
        v = 0xE0;
    if (colour & 4)
        v |= 0x1C;
    if (colour & 1)
        v |= 0x03;
    return v;
}

static void convert(void)
{
    uint8_t i = 0;
    const uint8_t *palette = SP_PTR(0x6000);

    ZXN_WRITE_MMU3(PAGE_HEADER);
    do {
        MAP_P[i] = *palette;
        palette += 2;
    } while (++i);
    window_close();
    rows_map(0, PIC_ROWS);
    sp_pal_8bit_ramp(RPC_SELECT_LAYER_2_PALETTE_0, 0, 0);
    converted = 1;
}

/* A new ink and paper for one row. In an enhanced picture an ink other than
 * the paper gives shades of the ink on black. */
static void row_attr(uint8_t row, uint8_t attr)
{
    uint8_t i = 0, v, mask;
    uint8_t new_ink = INK_OF(attr), new_paper = PAPER_OF(attr);

    mask = parts(new_ink);
    do {
        if (!enhanced) {
            v = (i & CLASS) | (is_paper(i) ? new_paper : new_ink);
        } else if (new_ink == new_paper) {
            v = mask;
        } else {
            v = ((i >> 5) * 2 + ((i >> 2) & 7) * 5 + (i & 3) * 2) >> 3;
            v = ((v << 5) | (v << 2) | (v >> 1)) & mask;
        }
        MAP_P[i] = v;
    } while (++i);
    rows_map(row, 1);
}

/* A new ink for one row on a black paper. */
static void row_ink(uint8_t row, uint8_t new_ink)
{
    uint8_t i = 0;
    uint8_t mask = parts(new_ink);

    do {
        if (enhanced)
            MAP_P[i] = i & mask;
        else
            MAP_P[i] = is_paper(i) ? i : (i & CLASS) | new_ink;
    } while (++i);
    rows_map(row, 1);
}

/* Makes the map that XORs colours, as an XOR of the attributes does. An
 * original picture has 64 pixel values. */
static void xor_map(uint8_t attr)
{
    uint8_t i = 0, v;
    uint8_t ink = attr & 7, paper = (attr >> 3) & 7;
    uint8_t mask = parts(ink);

    do {
        if (enhanced) {
            v = i ^ mask;
            if (v == 0xE3)          /* the colour that does not show */
                v = 0xE7;
        } else {
            v = i ^ (is_paper(i) ? paper : ink);
        }
        MAP_P[i] = v;
        ++i;
    } while (enhanced ? i : i < 64);
}

static uint8_t recolour_step(uint8_t scene, uint8_t step)
{
    uint8_t row;

    switch (scene) {
    case PICS_DEATH:
        if (step < PIC_ROWS)
            row_attr(step, 0x12);
        else if (step < PIC_ROWS + 8) {
            xor_map(0x3F);
            rows_map(0, PIC_ROWS);
        } else
            return 0;
        break;
    case PICS_ARREST:
        if (step >= PIC_ROWS)
            return 0;
        row_attr(step, 0x00);
        break;
    case PICS_TAKEOFF_WIN:
        if (step >= 5)
            return 0;
        row_attr(step, 0x05);
        break;
    default:
        if (step < 5)
            row_ink(4 - step, 4);
        else if (step < 45)
            for (row = 0; row != sizeof(bands); ++row) {
                xor_map(bands[row]);
                rows_map(row, 1);
                if (row != PIC_ROWS / 2)
                    rows_map(PIC_ROWS - 1 - row, 1);
            }
        else
            return 0;
    }
    return 1;
}

void *scene_play(uint8_t scene)
{
    uint8_t step;

    window_open();
    if (enhanced && !converted)
        convert();
    for (step = 0; recolour_step(scene, step); ++step) {
        window_close();
        scene_sound(scene, step);
    }
    window_close();
    return 0;
}
