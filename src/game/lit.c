/* Strings and DATA of the BASIC program in the TAP. The program is a chain of
 * lines: number (high byte first), length, tokens. */
#include <stdlib.h>
#include <string.h>

#include "game/game.h"

#define PROGRAM       TAP_BASIC(23755)

#define TOKEN_CODE    0xAF
#define TOKEN_VAL     0xB0
#define TOKEN_CHR     0xC2
#define TOKEN_DATA    0xE4
#define NUMBER        0x0E      /* five bytes of a number follow */

char z_str[Z_SIZE];
static uint8_t z_len;

static uint16_t at;             /* the reader's place in the TAP */
static uint16_t line_end;       /* the first byte after its line */

void z_clear(void)
{
    z_len = 0;
    z_str[0] = 0;
}

void z_char(char c)
{
    if (z_len != Z_SIZE - 1) {
        z_str[z_len++] = c;
        z_str[z_len] = 0;
    }
}

void z_text(const char *text)
{
    while (*text)
        z_char(*text++);
}

void z_cut(uint8_t n)
{
    memmove(z_str, z_str + n, z_len - n + 1);
    z_len -= n;
}

void z_number(uint16_t n)
{
    char digits[6];

    utoa(n, digits, 10);
    z_text(digits);
}

/* Goes to the first line with this number or a higher one. */
static void line_find(uint16_t line)
{
    uint16_t number;

    line_end = PROGRAM;
    do {
        at = line_end;
        number = ((uint16_t)tap_byte(at) << 8) | tap_byte(at + 1);
        at += 4;
        line_end = at + (tap_byte(at - 2) | ((uint16_t)tap_byte(at - 1) << 8));
    } while (number < line);
}

/* Moves past numbers and colour codes to the next byte that is a token or a
 * character. Returns it, or 0 at the end of the line. */
static uint8_t token(void)
{
    uint8_t c;

    while (at < line_end) {
        c = tap_byte(at++);
        if (c == NUMBER)
            at += 5;
        else if (c >= 16 && c <= 21)
            ++at;
        else if (c != ' ')
            return c;
    }
    return 0;
}

/* Copies up to the quote that ends the string. */
static void copy(void)
{
    uint8_t c;

    while ((c = tap_byte(at++)) != '"')
        z_char(c);
}

void z_lit(uint16_t line, uint8_t k)
{
    uint8_t c, before;

    line_find(line);
    before = 0;
    while ((c = token()) != 0) {
        if (c == '"') {
            if (before != TOKEN_VAL && before != TOKEN_CODE && !k--) {
                copy();
                return;
            }
            while (tap_byte(at++) != '"')
                ;
        }
        before = c;
    }
}

void say(uint16_t line, uint8_t k)
{
    z_clear();
    z_lit(line, k);
}

void restore(uint16_t line)
{
    do {
        line_find(line);
        line = (((uint16_t)tap_byte(at - 4) << 8) | tap_byte(at - 3)) + 1;
    } while (token() != TOKEN_DATA);
}

void read_z(void)
{
    uint8_t c;

    z_clear();
    while ((c = token()) != 0 && c != ',') {
        if (c == '"') {
            copy();
        } else if (c == TOKEN_CHR) {
            /* CHR$ n+"...": the value of n is in the five bytes after its
             * digits. */
            while (tap_byte(at++) != NUMBER)
                ;
            z_char(tap_byte(at + 2));
            at += 5;
        }
    }
}

uint8_t read_word(char *word)
{
    char keep[W_SIZE];
    uint8_t n;

    /* z_str holds the words still to parse. */
    strcpy(keep, z_str);
    read_z();
    n = z_str[0];
    strcpy(word, z_str + 1);
    z_clear();
    z_text(keep);
    return n;
}

void z_object(uint8_t n)
{
    n -= O_FIRST;
    if (n >= O_SMALL_KEY - O_FIRST)     /* both keys are string 11 */
        --n;
    z_lit(2, n);
}

/* The string of line 3 for objects 90 to 112. */
#define NONE 0xFF
static const uint8_t adjectives[] = {
    0, 1, NONE, 0, 2, NONE, 3, 4, 5, NONE, 6, 7,
    8, 9, 9, 9, NONE, 10, 11, 0, NONE, NONE, NONE
};

void z_article(uint8_t n)
{
    if (n <= 107)
        z_lit(4, 0);
    if (n == 106 || n == 107)
        z_lit(4, 1);
    if (n >= 108)
        z_lit(4, 2);
    z_lit(4, 3);
    if (adjectives[n - O_FIRST] != NONE)
        z_lit(3, adjectives[n - O_FIRST]);
    z_object(n);
}

void z_any(uint8_t n)
{
    z_lit(6, n > 102 && n != 106 && n != 107);
}

void z_direction(uint8_t n)
{
    if (n >= 1 && n <= 8)
        z_lit(5, n - 1);
}
