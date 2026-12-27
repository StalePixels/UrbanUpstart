/* The original's picture streams, drawn on Layer 2. Every line, fill and
 * stamp has its own colour in every pixel. The graphics commands count y from
 * the bottom of the screen: line = 175 - y. */
#include <string.h>
#include "mem/mem.h"
#include "draw/draw.h"
#include "layer2/layer2.h"
#include "pics/inside.h"

#define RECORDS       TAP_CODE(49768U)  /* 8 bytes for each location */
#define STAMPS        (59144U - 17604U) /* stamp n is at n * 144 */
#define LARGE_STAMPS  30                /* up to this number: 6 rows, not 3 */

static uint16_t at;                     /* the next byte of the stream */
static uint8_t ink, paper;
static uint8_t pen, pen_area, pen_mark; /* what plot draws with */
static uint16_t filled;                 /* bit n: a fill used colour n */
static uint8_t cell[8];

/* The operands that follow each command. Command 5 has its text after them. */
static const uint8_t operands[17] = { 0, 2, 5, 3, 1, 3, 0, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3 };

static uint8_t next(void)
{
    return tap_byte(at++);
}

static void colour_set(uint8_t attr)
{
    ink = INK_OF(attr);
    paper = PAPER_OF(attr);
    pen_area = AREA | ink;
    pen_mark = MARK | paper;
}

/* One pixel of a line or a stamp. On an area of its own colour it would not
 * show, so it takes the paper colour there. */
static void plot(uint8_t x, uint8_t y)
{
    uint8_t *p;
    uint8_t page = y >> 5;

    if (page != l2_page)
        l2_map(page);
    p = SP_PTR(0x6000 | ((uint16_t)(y & 31) << 8) | x);
    if (*p == pen_area)
        *p = pen_mark;
    else if ((*p & CLASS) != MARK)
        *p = pen;
}

static void plot16(int16_t x, int16_t y, uint8_t colour)
{
    (void)colour;
    plot((uint8_t)x, (uint8_t)y);
}

static void fill(uint8_t x, uint8_t y, uint8_t dir)
{
    uint8_t ground = (uint8_t)sp_l2_256_pixel_get(x, y);

    /* A line can cover the first start pixel: the fill then starts at the
       next one. */
    if (ground & CLASS) {
        if (dir <= SP_L2_RUN_RIGHT)
            ground = (uint8_t)sp_l2_256_pixel_get(x, y - 1);
        else
            ground = (uint8_t)sp_l2_256_pixel_get(x + 1, y);
        if (ground & CLASS)
            return;
    }
    sp_l2_256_fill_runs(x, y, dir, pen_area, ground);
    filled |= 1U << ink;
}

static void stamp(uint8_t n, uint8_t row, uint8_t col)
{
    uint8_t *p = SP_PTR(FILE_BUF);
    uint8_t rows = n <= LARGE_STAMPS ? 6 : 3;
    uint8_t c, i, x, y;
    uint8_t bits = 0;

    tap_read(STAMPS + n * 144U, p, rows * 48U);
    pen = pen_area;
    for (y = row << 3; rows; --rows, y += 8) {
        x = col << 3;
        for (c = 6; c; --c, x += 8, p += 8) {
            if (!(filled & (1U << ink))) {
                sp_l2_256_blit8_1bit(x, y, p, pen_area);
                continue;
            }
            for (i = 0; i != 64; ++i) {
                if (!(i & 7))
                    bits = p[i >> 3];
                if (bits & 0x80)
                    plot(x + (i & 7), y + (i >> 3));
                bits <<= 1;
            }
        }
    }
}

/* Gives the background in a character cell the colour paper. */
static void cell_paper(uint8_t x, uint8_t y)
{
    uint8_t *p;
    uint8_t i, j;

    for (j = 8; j; --j, ++y) {
        if (y >> 5 != l2_page)
            l2_map(y >> 5);
        p = SP_PTR(0x6000 | ((uint16_t)(y & 31) << 8) | x);
        for (i = 8; i; --i, ++p)
            if (!(*p & CLASS))
                *p = paper;
    }
}

/* Characters at a cell. They have colour codes among them, and those hold
 * for this text only. */
static void text(void)
{
    uint8_t old_ink = ink, old_paper = paper;
    uint8_t y = next() << 3;
    uint8_t x = next() << 3;
    uint8_t n = next();
    uint8_t inverse = 0, over = 0;
    uint8_t c, i;

    while (n--) {
        c = next();
        if (c < ' ') {
            i = next();
            --n;
            if (c == 0x10)
                ink = i;
            else if (c == 0x11)
                paper = i;
            else if (c == 0x14)
                inverse = i ? 0xFF : 0;
            else
                over = i;
            continue;
        }
        window_close();             /* the tiles of the text */
        memcpy(cell, SP_PTR(TMAP_DEFS + c * 8U), 8);
        if (over)
            cell_paper(x, y);
        else
            sp_l2_256_rect_fill(x, y, 8, 8, paper);
        for (i = 0; i != 8; ++i)
            cell[i] ^= inverse;
        sp_l2_256_blit8_1bit(x, y, cell, AREA | ink);
        x += 8;
        if (!x)
            y += 8;
    }
    ink = old_ink;
    paper = old_paper;
}

/* New ink and paper for the top rows. The shapes stay. */
static void recolour(uint8_t rows, uint8_t attr)
{
    uint8_t *map = SP_PTR(MAP);
    uint8_t i = 0;

    do {
        map[i] = (i & CLASS) | ((i & CLASS) == PAPER || (i & CLASS) == MARK
                                ? PAPER_OF(attr) : INK_OF(attr));
    } while (++i);
    rows_map(0, rows);
    filled |= 1U << INK_OF(attr);
}

uint16_t stream_find(uint8_t location)
{
    uint16_t record = RECORDS - 8 + location * 8U;
    uint16_t address = tap_byte(record + 6) | ((uint16_t)tap_byte(record + 7) << 8);

    return address ? TAP_CODE(address) : 0;
}

uint8_t stream_border(uint16_t place)
{
    uint8_t v;

    at = place;
    while ((v = next()) <= 16) {
        at += operands[v];
        if (v == 5)
            at += tap_byte(at - 1);
    }
    return colours[v - 17];
}

uint8_t stream_draw(uint16_t place)
{
    uint8_t o[5];
    uint8_t x = 0, y = 0;       /* the current position */
    uint8_t v, i, n;

    at = place;
    filled = 0;
    colour_set(0x38);
    while ((v = next()) <= 16) {
        if (v == 5) {
            text();
            continue;
        }
        n = operands[v];
        for (i = 0; i != n; ++i)
            o[i] = next();
        pen = LINE | ink;
        switch (v) {
        case 1:
            x = o[0];
            y = 175 - o[1];
            plot(x, y);
            break;
        case 2:
            /* A length and its direction, plus 2, on each axis, and the angle
               of an arc in 1/16 radian, plus 128. */
            i = x + o[0] * (o[1] - 2);
            n = y - o[2] * (o[3] - 2);
            if (o[4] == 128)
                sp_draw_line8(x, y, i, n, plot);
            else
                sp_draw_arc8(x, y, i, n, (o[4] - 128) * 163 / 16, plot);
            x = i;
            y = n;
            break;
        case 3:
            sp_draw_ellipse(o[0], 175 - o[1], o[2], o[2], 0, plot16);
            break;
        case 4:
            colour_set(o[0]);
            break;
        case 6:
            sp_l2_256_rect_fill(0, 0, 0, PIC_LINES, paper);
            break;
        case 7:
            recolour(o[0], o[1]);
            break;
        case 8:
            fill(o[0], 175 - o[1], SP_L2_RUN_LEFT);
            break;
        case 9:
            fill(o[0], 175 - o[1], SP_L2_RUN_RIGHT);
            break;
        case 10:
            fill(o[0], 175 - o[1], SP_L2_RUN_DOWN);
            break;
        case 11:
            fill(o[0], 175 - o[1], SP_L2_RUN_UP);
            break;
        case 16:
            stamp(o[0], o[1], o[2]);
            break;
        }
    }
    return colours[v - 17];
}
