/* Inside bank game. "Line n" in a comment is a line of the original's BASIC
 * program, and the names are those of its variables. */
#ifndef GAME_H
#define GAME_H

#include <stdint.h>

#include "uu.h"

/* --- lit.c: texts and data in the TAP --------------------------------------*/

#define Z_SIZE  224
#define W_SIZE  40

extern char z_str[Z_SIZE];          /* z$: the text to print, or the words to parse */

void z_clear(void);
void z_char(char c);
void z_text(const char *text);
void z_cut(uint8_t n);                  /* takes the first n characters off */
void z_number(uint16_t n);
void z_lit(uint16_t line, uint8_t k);   /* adds string k of a line. Strings
                                           after VAL and CODE do not count */
void say(uint16_t line, uint8_t k);     /* z_str = string k of a line */

void restore(uint16_t line);            /* the DATA line at or after `line` */
void read_z(void);                      /* z_str = the next string of the DATA */
uint8_t read_word(char *word);          /* the next word, and its number */

/* The names of an object, 90 to 112, added to z_str. */
void z_object(uint8_t n);               /* FN O$: "coat" */
void z_article(uint8_t n);              /* FN P$: "a white coat" */
void z_any(uint8_t n);                  /* FN Q$: "one" or "any" */
void z_direction(uint8_t n);            /* FN D$, n 1 to 8 */

/* --- text.c: rows 10 to 22 --------------------------------------------------*/

void scroll(void);
void pr(void);                          /* line 7900: prints z_str, wrapped, and
                                           leaves it empty */
void row_z(uint8_t col, uint8_t up);    /* z_str at row 21, then `up` scrolls */

/* --- input.c ----------------------------------------------------------------*/

uint8_t key_get(void);                  /* a key that went down, or that
                                           repeats, or 0. Waits one frame */
uint8_t key_wait(void);                 /* the next key that goes down */
void input(void);                       /* line 7800: a line into z_str. GRAPH
                                           changes the picture mode */

/* --- sound.c ----------------------------------------------------------------*/

extern uint8_t noise_count;             /* the original's byte at 49665 */

void sound_init(void);
/* `gap` is the silence after the sound, in frames: the time that the BASIC
 * program takes to come to its next statement. */
void beep(uint8_t sixtieths, uint8_t semitones, uint8_t gap);   /* from middle C up */
void beep_fraction(uint8_t sixtieths, uint8_t semitones, uint8_t part, uint8_t gap);
void noise(uint8_t gap);
void siren(void);                       /* the notes of line 6610 */
void *scene_step(void *scene_and_step); /* scene_sound in uu.h */

/* --- parse.c ----------------------------------------------------------------*/

extern uint8_t vn, nn, n2n, p1n, p2n, a1n, not_known, end, and_more;
extern char w_str[W_SIZE];                  /* w$: the last word */
extern char s_str[W_SIZE];                  /* s$: the words after AND */
extern char g_str[W_SIZE];                  /* g$: the second noun */
extern char d_str[W_SIZE];                  /* d$: the first noun */
extern uint32_t no;                     /* the number in w_str, or NO_NUMBER */

#define NO_NUMBER 0xFFFFFFFFUL

void parse(void);                       /* line 7000 */
void number(void);                      /* line 6800 */

/* --- verbs.c ----------------------------------------------------------------*/

#define FLAG(n)     uu.flags[(n) - FLAG_FIRST]
#define DATA(n)     uu.room[(n) - 1]    /* FN D: the record of the location */

#define HELD        0                   /* the place of an object */
#define NOWHERE     101

#define F_DOOR      73
#define F_RUSTY     74
#define F_UMBRELLA  76
#define F_OVER      77
#define F_PAPERS    79
#define F_BOOK      80
#define F_BAIT      81
#define F_ENGINE    82
#define F_INJURY    83
#define F_CHARGE    84
#define F_MOVED     86
#define F_STRONG    87
#define F_WORN      88
#define F_SAVE_POS  89
#define F_SAVE_CA   72

#define O_FIRST     90
#define O_SUIT      91
#define O_BOOK      92
#define O_BOX       94
#define O_LETTER    95
#define O_CARD      96
#define O_LAGER     97
#define O_TRAP      98
#define O_FIVER     99
#define O_COAT      100
#define O_KEY       101
#define O_SMALL_KEY 102
#define O_BOOTS     103
#define O_SCISSORS  104
#define O_UMBRELLA  106
#define O_HAT       107
#define O_PAPERS    108
#define O_TAPE      109
#define O_CHEESE    110
#define O_FOOD      111
#define O_MILK      112
#define O_LAST      112

#define W_IN        209                 /* IN after the first noun */
#define W_OFF       210
#define W_ON        211
#define W_WITH      212
#define W_TO        213
#define W_ALL       255
#define W_LARGE     170
#define W_SMALL     171
#define W_DOOR      139

uint16_t rnd(void);                     /* RND, times 65536 */
void verb(void);                        /* line 500 */

/* --- turn.c -----------------------------------------------------------------*/

uint8_t start_value(uint8_t flag);      /* of a flag in a new game */

#endif
