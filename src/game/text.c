/* The text rows. Text goes in at row 21 and moves up. */
#include <string.h>

#include "mem/mem.h"
#include "tilemap/tilemap.h"
#include "game/game.h"

#define CELL        2
#define MAP_ROW     (40 * CELL)
#define ROW_PTR(r)  SP_PTR(TMAP_MAP + ROW(r) * MAP_ROW + COL(0) * CELL)

/* Rows 10 to 23 up by one. */
void scroll(void)
{
    uint8_t *row = ROW_PTR(ROW_TEXT);
    uint8_t n;

    for (n = ROW_TEXT; n != ROWS - 1; ++n) {
        memcpy(row, row + MAP_ROW, COLS * CELL);
        row += MAP_ROW;
    }
    screen_fill(ROWS - 1, 1, A_TEXT);
}

void row_z(uint8_t col, uint8_t up)
{
    screen_text(ROW_INPUT, col, z_str, A_TEXT);
    while (up--)
        scroll();
    z_clear();
}

/* Lines 7910 to 7960. The space that each pass adds can leave a line with only
 * a space, and that line is printed. */
void pr(void)
{
    char row[COLS + 1];
    uint8_t n, len;

    do {
        if (z_str[0] != ' ' || z_str[1])
            z_char(' ');
        len = strlen(z_str);
        n = len < COLS ? len : COLS;
        while (n && z_str[n - 1] != ' ')
            --n;
        if (!n)
            n = len < COLS ? len : COLS;
        memcpy(row, z_str, n);
        row[n] = 0;
        screen_text(ROW_INPUT, 0, row, A_TEXT);
        z_cut(n);
        scroll();
    } while (z_str[0]);
    scroll();
}
