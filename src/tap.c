/* The bytes of the TAP, for code in any bank. */
#include <arch/zxn.h>

#include "uu.h"

uint8_t tap_byte(uint16_t offset) __naked __preserves_regs(b,c,iyl,iyh) __z88dk_fastcall
{
    (void)offset;
__asm
    push bc
    ld bc,#__IO_NEXTREG_REG
    ld a,#__REG_MMU7
    out (c),a
    inc b
    in e,(c)                    ; the page in MMU7 now
    ld a,h
    rlca
    rlca
    rlca
    and a,#0x07
    add a,#32                   ; TAP_PAGE
    nextreg __REG_MMU7,a
    ld a,h
    or a,#0xE0
    ld h,a
    ld l,(hl)
    ld h,#0
    ld a,e
    nextreg __REG_MMU7,a
    pop bc
    ret
__endasm;
}

/* The same routine in C. It is not compiled.

uint8_t tap_byte(uint16_t offset) __z88dk_fastcall
{
    uint8_t old = ZXN_READ_REG(REG_MMU7), value;

    ZXN_WRITE_MMU7(TAP_PAGE + (offset >> 13));
    value = *(uint8_t *)(0xE000 | offset);
    ZXN_WRITE_MMU7(old);
    return value;
}
 */

void tap_read(uint16_t offset, void *dst, uint16_t len)
{
    uint8_t *p = dst;

    while (len--)
        *p++ = tap_byte(offset++);
}
