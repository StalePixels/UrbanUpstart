/*
 * uu.h - what every part of the program shares: the page plan, the way to the
 * data of the original in the TAP, the screen layout and the state block.
 *
 * The program runs with interrupts off, at 28 MHz.
 */
#ifndef UU_H
#define UU_H

#include <stdint.h>

/* --- page plan: physical 8K pages ------------------------------------------
 *
 *  4, 5, 0, 1   main memory, 0x8000 to 0xBFFF, and the bank under 0xC000
 *  10           0x4000 to 0x4FFF: FILE_BUF. From 0x5B00: NextZXOS variables
 *  11           0x6000: the tilemap. 0x6C00: its tiles
 *  18 to 23     Layer 2, 16K banks 9 to 11
 *  28 to 30, 40 to 42   SPO/OGE (spooge.h)
 *  32 to 37     the whole TAP
 *  48, 49       16K bank 24: the pictures, CODE bank `pics`
 *  56, 57       16K bank 28: the game, CODE bank `game`
 *  80 to 86     a picture from the NEX file
 */
#define L2_BANK       9
#define TAP_PAGE      32
#define TAP_PAGES     6
#define PAGE_GAME     56

/* A 4K buffer in main memory for file calls. It is free
 * between two calls: nothing keeps data in it. */
#define FILE_BUF      0x4000
#define FILE_BUF_SIZE 4096

#define TMAP_MAP      0x6000
#define TMAP_DEFS     0x6C00

/* --- the TAP ---------------------------------------------------------------
 *
 * The byte at offset n of the TAP file is in page TAP_PAGE + (n >> 13), at
 * n & 0x1FFF. These offsets turn an address of the original into a TAP offset.
 */
#define TAP_SIZE      47934U
#define TAP_CODE(a)   ((uint16_t)((a) - 17604U))    /* 48960 to 65535 */
#define TAP_BASIC(a)  ((uint16_t)((a) - 16591U))    /* 23755 to 47868 */

/* In main memory, for code in any bank. They map MMU7 and put it back.
 * `dst` must be below 0xE000. */
uint8_t tap_byte(uint16_t offset) __preserves_regs(b,c,iyl,iyh) __z88dk_fastcall;
void tap_read(uint16_t offset, void *dst, uint16_t len);

/* --- the screen ------------------------------------------------------------
 *
 * The 256x192 screen of the original is the middle of the 40x32 tilemap:
 * its row r and column c are row r + 4 and column c + 4 of the map.
 *
 * Rows 0 to 8 are the picture, on Layer 2, 256x192 mode, lines 0 to 71. The
 * tilemap is over Layer 2 and is clear there. Row 9 is the divider. The rows
 * below it are text on an opaque paper, so what Layer 2 holds from line 72
 * down does not show. Around the 256x192 area the fallback colour, NextReg
 * 0x4A, is the border. The ULA screen is off.
 */
#define PIC_ROWS      9

/* The colours of the text cells: attributes of the tilemap in text mode. */
#define A_CLEAR       0x00      /* shows Layer 2 */
#define A_TEXT        0x02      /* black on white */
#define A_INPUT       0x04      /* red on white */
#define A_DIVIDER     0x06      /* blue on white */
#define A_BLOCK       0x08      /* bright magenta on white */
#define A_PROMPT      0x0A      /* bright white on black */
#define A_CURSOR      0x0C      /* white on red */

#define T_DIVIDER     1         /* the tile of the divider, from the TAP */
/* WORKAROUND(z88dk const-sum-overflow-warning): the plain form of T_CURSOR and
 * T_SOLID has no cast; zsdcc warns about its overflow. */
#define T_BLOCKS      128       /* 16 block graphics, as the Spectrum has them */
#define T_CURSOR      ((uint8_t)(T_BLOCKS + 4))
#define T_SOLID       ((uint8_t)(T_BLOCKS + 15))

/* Row 0 to 23 and column 0 to 31 of the original's screen. */
#define ROW(r)        ((r) + 4)
#define COL(c)        ((c) + 4)
#define COLS          32
#define ROW_DIVIDER   9
#define ROW_TEXT      10
#define ROW_INPUT     21
#define ROWS          24

void screen_init(void);
void screen_font(void);                         /* loads the tiles again */
void screen_fill(uint8_t first, uint8_t rows, uint8_t attr);
void screen_text(uint8_t row, uint8_t col, const char *s, uint8_t attr);

/* The numbers of keys that have no character, from in_inkey, except KEY_GRAPH:
 * CAPS SHIFT + 9, for which in_inkey gives the number of KEY_LEFT. */
#define KEY_GRAPH     15
#define KEY_LEFT      8
#define KEY_RIGHT     9
#define KEY_DOWN      10
#define KEY_UP        11
#define KEY_DELETE    12
#define KEY_ENTER     13

/* --- sound of the scenes ----------------------------------------------------
 *
 * Plays the sound that goes with step `step`, from 0, of scene `scene`
 * (PICS_* in pics/pics.h), and returns 1, or returns 0 at once when the scene
 * has no such step. pics_scene does each recolour step, then calls this:
 *
 *   PICS_DEATH          0 to 8: rows 0 to `step` red.  9 to 16: colours inverted
 *   PICS_ARREST         0 to 8: rows 0 to `step` black
 *   PICS_TAKEOFF_WIN    0 to 4: rows 0 to `step` cyan ink on black. The
 *                       take-off, played before the end of the flight is known
 *   PICS_TAKEOFF_CRASH  0 to 4: ink of row 4 - `step` green.  5 to 44: the
 *                       colour bands. Played after PICS_TAKEOFF_WIN
 */
uint8_t scene_sound(uint8_t scene, uint8_t step);

/* --- the state block ------------------------------------------------------*/

#define STAGE_START     0
#define STAGE_TITLE     4       /* the title waits for a key */
#define STAGE_INPUT     5       /* the input line waits for keys */
#define STAGE_AGAIN     6       /* "another go" waits for a key */
#define STAGE_BUSY      7       /* a turn is in progress */

#define FLAG_FIRST      60
#define FLAG_COUNT      53      /* flags 60 to 112, as the original saves them */

typedef struct {
    char marker[8];             /* UUSTATE and a 0, made at start-up */
    uint8_t stage;              /* STAGE_* */
    uint8_t unused[2];          /* the tests count on the places of the rest */
    uint8_t pos;                /* location of the player, 1 to 100 */
    int8_t ca;                  /* objects carried */
    uint8_t inputs;             /* input lines asked for, modulo 256 */
    uint16_t seed;              /* of the random sequence */
    uint8_t flags[FLAG_COUNT];
    uint8_t room[13];           /* the unpacked record of the location */
} uu_state_t;

extern uu_state_t uu;
void state_init(void);

/* The name of the saved game, in the folder of the NEX. It is in main memory,
 * where the file calls can read it. */
extern char sav_name[];

/* --- entry points -----------------------------------------------------------*/

void *game_run(void);       /* bank game: never returns */

#endif
