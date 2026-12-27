/* The keyboard, and the input line with its history. */
#include <input.h>
#include <string.h>
#include <z80.h>

#include "irq/irq.h"
#include "tilemap/tilemap.h"
#include "pics/pics.h"
#include "game/game.h"

#define LINE_MAX    30          /* characters, as line 7860 allows */
#define HISTORY     8           /* lines */

#define REPEAT_FIRST  25        /* frames before a held key repeats */
#define REPEAT_NEXT   3

static uint8_t key_last;        /* the key that is down, 0 for none */
static uint8_t key_shift;       /* the shift keys when it went down */
static uint8_t key_frames;      /* to its next repeat */

static char history[HISTORY][LINE_MAX + 1];
static uint8_t history_count;

/* The half rows of the keyboard, and their keys without the shift keys. */
static const uint16_t rows[8] = {
    0xFEFE, 0xFDFE, 0xFBFE, 0xF7FE, 0xEFFE, 0xDFFE, 0xBFFE, 0x7FFE
};
static const uint8_t row_keys[8] = { 0x1E, 0x1F, 0x1F, 0x1F, 0x1F, 0x1F, 0x1F, 0x1D };

/* Bit 0: CAPS SHIFT is up. Bit 1: SYMBOL SHIFT is up. */
static uint8_t shifts(void)
{
    return (z80_inp(0xFEFE) & 1) | (z80_inp(0x7FFE) & 2);
}

/* Is a key other than the shift keys down? */
static uint8_t any_key(void)
{
    uint8_t n;

    for (n = 0; n != 8; ++n)
        if (~z80_inp(rows[n]) & row_keys[n])
            return 1;
    return 0;
}

uint8_t key_get(void)
{
    uint8_t k, shift;

    sp_frame_wait(1);
    if (!any_key()) {
        key_last = 0;
        return 0;
    }
    k = (uint8_t)in_inkey();
    if (!k)                     /* two keys */
        return 0;
    if (k == KEY_LEFT && !(z80_inp(0xEFFE) & 2))
        k = KEY_GRAPH;
    shift = shifts();
    if (k == key_last) {
        if (--key_frames)
            return 0;
        key_frames = REPEAT_NEXT;
        return k;
    }
    /* A shift key that goes up first makes another character of the same key.
     * It counts only after the key was up. */
    if (key_last && shift != key_shift)
        return 0;
    key_last = k;
    key_shift = shift;
    key_frames = REPEAT_FIRST;
    return k;
}

uint8_t key_wait(void)
{
    uint8_t k;

    do {
        sp_frame_wait(1);
    } while (any_key());
    for (;;) {
        k = key_get();
        if (k)
            return k;
    }
}

static char line[LINE_MAX + 1];
static uint8_t cursor;

/* The line from column 1, and one clear cell after it. */
static void draw(void)
{
    uint8_t len = strlen(line);

    screen_text(ROW_INPUT, 1, line, A_INPUT);
    if (len < COLS - 1)
        sp_tmap_blank(ROW(ROW_INPUT), COL(1 + len), COLS - 1 - len, ' ', A_INPUT);
    if (cursor == len) {
        sp_tmap_blank(ROW(ROW_INPUT), COL(1 + cursor), 1, T_CURSOR, A_INPUT);
    } else {
        sp_tmap_blank(ROW(ROW_INPUT), COL(1 + cursor), 1, line[cursor], A_CURSOR);
    }
}

static void insert(char c)
{
    uint8_t len = strlen(line);

    if (len == LINE_MAX)
        return;
    memmove(line + cursor + 1, line + cursor, len - cursor + 1);
    line[cursor++] = c;
}

static void history_add(void)
{
    if (!line[0] || (history_count && !strcmp(history[0], line)))
        return;
    memmove(history[1], history[0], (HISTORY - 1) * (LINE_MAX + 1));
    strcpy(history[0], line);
    if (history_count != HISTORY)
        ++history_count;
}

void input(void)
{
    uint8_t k, shown;           /* shown: 0 for the new line, n for history n - 1 */

    line[0] = 0;
    cursor = 0;
    shown = 0;
    screen_text(ROW_INPUT, 0, ">", A_INPUT);
    draw();
    ++uu.inputs;
    uu.stage = STAGE_INPUT;
    for (;;) {
        k = key_get();
        if (!k)
            continue;
        if (k == KEY_ENTER) {
            if (key_frames == REPEAT_FIRST)
                break;
            continue;           /* ENTER does not repeat */
        }
        if (k >= 'a' && k <= 'z')
            k -= 'a' - 'A';
        switch (k) {
        case KEY_GRAPH:
            if (key_frames == REPEAT_FIRST)
                pics_toggle();
            break;
        case KEY_LEFT:
            if (cursor)
                --cursor;
            break;
        case KEY_RIGHT:
            if (line[cursor])
                ++cursor;
            break;
        case KEY_UP:
            if (shown != history_count) {
                strcpy(line, history[shown++]);
                cursor = strlen(line);
            }
            break;
        case KEY_DOWN:
            if (shown) {
                line[0] = 0;
                if (--shown)
                    strcpy(line, history[shown - 1]);
                cursor = strlen(line);
            }
            break;
        case KEY_DELETE:
            if (cursor) {
                --cursor;
                memmove(line + cursor, line + cursor + 1, strlen(line + cursor));
            }
            break;
        default:
            if (k >= ' ' && k <= 'Z')   /* line 7810 */
                insert(k);
        }
        draw();
    }
    uu.stage = STAGE_BUSY;
    cursor = strlen(line);
    draw();
    sp_tmap_blank(ROW(ROW_INPUT), COL(1 + cursor), 1, ' ', A_INPUT);
    history_add();
    z_clear();
    z_text(line);
    scroll();
}
