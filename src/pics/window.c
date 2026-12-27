/* Layer 2 at 0x6000, in MMU3, one 8K page of 32 lines at a time. */
#include <arch/zxn.h>
#include "mem/mem.h"
#include "pics/inside.h"

uint8_t l2_page;
static uint8_t old2, old3;

void window_open(void)
{
    old2 = ZXN_READ_REG(REG_MMU2);
    old3 = ZXN_READ_REG(REG_MMU3);
    l2_page = 0xFF;
}

void window_close(void)
{
    ZXN_WRITE_MMU2(old2);
    ZXN_WRITE_MMU3(old3);
    l2_page = 0xFF;
}

void l2_map(uint8_t page) __z88dk_fastcall
{
    l2_page = page;
    ZXN_WRITE_MMU3(SP_BANK16(L2_BANK) + page);
}

/* A line of 256 pixels at HL: each pixel becomes the byte of MAP at its
 * value. */
static void line_map(uint8_t *line) __naked __z88dk_fastcall
{
    (void)line;
__asm
    ld d,#+(0x4800 >> 8)        ; MAP
    ld b,#64
line_map_loop:
    ld e,(hl)
    ld a,(de)
    ld (hl),a
    inc l
    ld e,(hl)
    ld a,(de)
    ld (hl),a
    inc l
    ld e,(hl)
    ld a,(de)
    ld (hl),a
    inc l
    ld e,(hl)
    ld a,(de)
    ld (hl),a
    inc l
    djnz line_map_loop
    ret
__endasm;
}

void rows_map(uint8_t row, uint8_t rows)
{
    uint8_t y = row << 3;
    uint8_t n = rows << 3;

    do {
        if (y >> 5 != l2_page)
            l2_map(y >> 5);
        line_map(SP_PTR(0x6000 | ((uint16_t)(y & 31) << 8)));
        ++y;
    } while (--n);
}
