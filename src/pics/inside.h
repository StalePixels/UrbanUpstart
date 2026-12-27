/* inside.h - what the files of the pics bank share. */

#ifndef PICS_INSIDE_H
#define PICS_INSIDE_H

#include <stdint.h>
#include "uu.h"

#define PAGE_PICS     48        /* 16K bank 24 */
#define PAGE_STREAMS  80        /* 80 to 85: the streams of a picture */
#define PAGE_HEADER   86        /* its header */

#define PIC_LINES     (PIC_ROWS * 8)
#define LOCATIONS     100

/* The 256 new values of the pixels, for rows_map. */
#define MAP           (FILE_BUF + 0x0800)

/* Pixels of an original picture: a class and a Spectrum colour, 0 to 15.
 * Each class has the same 16 colours in the palette. */
#define CLASS         0x30
#define PAPER         0x00      /* the background: what a fill fills */
#define LINE          0x10
#define AREA          0x20      /* a fill, a stamp or text */
#define MARK          0x30      /* paper colour drawn on an area */

#define INK_OF(attr)    (((attr) & 7) | (((attr) >> 3) & 8))
#define PAPER_OF(attr)  (((attr) >> 3) & 15)

/* window.c: Layer 2 and other pages in MMU2 and MMU3 */
extern uint8_t l2_page;             /* the page of Layer 2 in MMU3, 0 to 5 */
void window_open(void);             /* keeps MMU2 and MMU3 */
void window_close(void);            /* puts them back */
void l2_map(uint8_t page) __z88dk_fastcall;
void rows_map(uint8_t row, uint8_t rows);   /* character rows, through MAP */

/* colour.c */
extern const uint8_t colours[16];   /* the Spectrum's, RRRGGGBB */
void spectrum_palette(void);        /* entry n: colour n & 15 */

/* draw.c */
uint16_t stream_find(uint8_t location); /* its place in the TAP, or 0 */
uint8_t stream_draw(uint16_t place);    /* these two return the border */
uint8_t stream_border(uint16_t place);

/* load.c */
void file_load(uint8_t picture, uint8_t streams);   /* into RAM */
void file_unpack(uint8_t streams);
void file_palette(void);

/* show.c */
extern uint8_t enhanced;            /* the picture shown is an enhanced one */
extern uint8_t converted;           /* its pixels are RRRGGGBB colours */
void *show_location(uint8_t location);
void *show_toggle(void);
void layer_open(uint8_t lines);

/* scene.c */
void *scene_play(uint8_t scene);

#endif
