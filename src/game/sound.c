/* The beeper. */
#include <string.h>
#include <arch/zxn.h>

#include "irq/irq.h"
#include "pics/pics.h"
#include "game/game.h"

uint8_t noise_count;

#define NOISE_MAX  50           /* the highest count that the game sets */
static uint8_t noise_rom[NOISE_MAX];

/* The noise takes its pulse widths from the ROM, at 0x03E8. */
static void rom_copy(void) __naked __preserves_regs(iyl,iyh)
{
__asm
    ld a,#REG_SPECTRUM_128K_MAPPING
    ld bc,#__IO_NEXTREG_REG
    out (c),a
    inc b
    in e,(c)
    in a,(__IO_DIVIDE_CONTROL)
    ld d,a
    push de                     ; NextReg 0x8E and port 0xE3 as they were
    ld a,e
    and a,#RSM_RAM_BANK_MASK
    or a,#0x03                  ; ROM 3
    nextreg REG_SPECTRUM_128K_MAPPING,a
    ld a,d
    and a,#~IDC_CONMEM & 0xFF
    out (__IO_DIVIDE_CONTROL),a
    ld hl,#0x03E8
    ld de,#_noise_rom
    ld bc,#50                   ; NOISE_MAX
    ldir
    pop de
    ld a,d
    out (__IO_DIVIDE_CONTROL),a
    ld a,e
    and a,#~RSM_CHANGE_RAM_BANK & 0xFF
    nextreg REG_SPECTRUM_128K_MAPPING,a
    ret
__endasm;
}

/* The same routine in C. It is not compiled.

static void rom_copy(void)
{
    uint8_t paging = ZXN_READ_REG(REG_SPECTRUM_128K_MAPPING);
    uint8_t divmmc = z80_inp(__IO_DIVIDE_CONTROL);

    ZXN_WRITE_REG(REG_SPECTRUM_128K_MAPPING, (paging & RSM_RAM_BANK_MASK) | 0x03);
    z80_outp(__IO_DIVIDE_CONTROL, divmmc & ~IDC_CONMEM);
    memcpy(noise_rom, (const void *)0x03E8, NOISE_MAX);
    z80_outp(__IO_DIVIDE_CONTROL, divmmc);
    ZXN_WRITE_REG(REG_SPECTRUM_128K_MAPPING, paging & ~RSM_CHANGE_RAM_BANK);
}
 */

void sound_init(void)
{
    rom_copy();
    noise_count = 10;
}

/* The original's routine at 49657, with its timing at 3.5 MHz. */
static void noise_play(uint8_t count) __naked __preserves_regs(iyl,iyh) __z88dk_fastcall
{
    (void)count;
__asm
    ld b,l
    ld hl,#_noise_rom
    ld d,#0x81
    ld e,#0x2C
noise_pulse:
    push bc
    ld a,(hl)                   ; takes the time of the border colour
    nop
    nop
    ld a,#0x10
    nop
    nop
    nop
    nop
    out (0xFE),a
    ld b,(hl)
    nop
    nop
noise_high:
    djnz noise_high
    ld b,d
noise_high_2:
    djnz noise_high_2
    res 4,a
    out (0xFE),a
    ld b,(hl)
noise_low:
    djnz noise_low
    inc hl
    ld b,e
    nop
    nop
noise_low_2:
    djnz noise_low_2
    nop
    inc e
    pop bc
    djnz noise_pulse
    ret
__endasm;
}

/* The same routine in C, without its exact times. It is not compiled.

static void noise_play(uint8_t count) __z88dk_fastcall
{
    uint8_t n, i, e = 0x2C;

    for (n = 0; n != count; ++n) {
        z80_outp(0xFE, 0x10);
        for (i = noise_rom[n]; --i; ) ;
        for (i = 0x81; --i; ) ;
        z80_outp(0xFE, 0);
        for (i = noise_rom[n]; --i; ) ;
        for (i = e++; --i; ) ;
    }
}
 */

void noise(uint8_t gap)
{
    ZXN_NEXTREG(REG_TURBO_MODE, __RTM_3MHZ);
    noise_play(noise_count);
    ZXN_NEXTREG(REG_TURBO_MODE, __RTM_28MHZ);
    sp_frame_wait(gap);
}

/* A square wave: `half` times 24 T states for each half, `cycles` waves. */
static void tone(uint16_t half, uint16_t cycles) __naked __preserves_regs(iyl,iyh) __z88dk_callee
{
    (void)half; (void)cycles;
__asm
    pop af
    pop hl
    pop bc
    push af
    ex de,hl                    ; DE = half, BC = cycles
tone_wave:
    ld a,#0x10
    out (0xFE),a
    ld l,e
    ld h,d
tone_high:
    dec hl
    ld a,h
    or a,l
    jp nz,tone_high
    out (0xFE),a                ; A = 0
    ld l,e
    ld h,d
tone_low:
    dec hl
    ld a,h
    or a,l
    jp nz,tone_low
    dec bc
    ld a,b
    or a,c
    jp nz,tone_wave
    ret
__endasm;
}

/* The same routine in C, without its exact times. It is not compiled.

static void tone(uint16_t half, uint16_t cycles) __z88dk_callee
{
    uint16_t i;

    do {
        z80_outp(0xFE, 0x10);
        for (i = half; --i; ) ;
        z80_outp(0xFE, 0);
        for (i = half; --i; ) ;
    } while (--cycles);
}
 */

/* Middle C to B, in sixteenths of a hertz. */
static const uint16_t octave[12] = {
    4186, 4435, 4699, 4978, 5274, 5588, 5920, 6272, 6645, 7040, 7459, 7902
};

#define TONE_CLOCK  4666667UL   /* 14 MHz / 2 halves / 24 T states, times 16 */

/* `part` is in 1/256 of a semitone, which the ROM takes as 5.77623% each. */
void beep_fraction(uint8_t sixtieths, uint8_t semitones, uint8_t part, uint8_t gap)
{
    uint32_t f, cycles;

    f = octave[semitones % 12];
    f <<= semitones / 12;
    f += (f * ((part * 3786UL) >> 8)) >> 16;
    cycles = f * sixtieths / (16 * 60);
    ZXN_NEXTREG(REG_TURBO_MODE, __RTM_14MHZ);
    /* The rest of each half wave takes the time of one more pass. */
    tone((uint16_t)(TONE_CLOCK / f) - 1, (uint16_t)cycles);
    ZXN_NEXTREG(REG_TURBO_MODE, __RTM_28MHZ);
    sp_frame_wait(gap);
}

void beep(uint8_t sixtieths, uint8_t semitones, uint8_t gap)
{
    beep_fraction(sixtieths, semitones, 0, gap);
}

void siren(void)
{
    uint8_t n;

    for (n = 0; n != 4; ++n) {
        beep(24, 12, 3);
        beep(24, 9, 3);
    }
}

void *scene_step(void *scene_and_step)
{
    uint8_t scene = (uint8_t)((uint16_t)scene_and_step >> 8);
    uint8_t step = (uint8_t)(uint16_t)scene_and_step;
    uint8_t played = 1;

    switch (scene) {
    case PICS_DEATH:                    /* lines 6200 and 6220 */
        if (step < 9) {
            beep(6, 45 - step * 5, 5);
        } else if (step < 17) {
            noise_count = 10;
            noise(4);
        } else {
            played = 0;
        }
        break;
    case PICS_ARREST:                   /* line 6420 */
        if (step < 9)
            noise(5);
        else
            played = 0;
        break;
    case PICS_TAKEOFF_WIN:              /* line 4420 */
        if (step < 5)
            beep(24, step + 1, 6);
        else
            played = 0;
        break;
    case PICS_TAKEOFF_CRASH:
        if (step < 5)
            beep(24, 4 - step, 6);
        else if (step < 45)
            noise(4);
        else
            played = 0;
        break;
    default:
        played = 0;
    }
    return (void *)(uint16_t)played;
}
