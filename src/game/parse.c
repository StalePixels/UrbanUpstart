/* The parser, lines 7000 to 7320 and 6800. */
#include <string.h>

#include "game/game.h"

#define W_LAST_VERB   89
#define W_GO          32
#define W_VERB_IN     40
#define FIRST_WORDS   9900      /* the DATA line of a letter: this + its code */

uint8_t vn, nn, n2n, p1n, p2n, a1n, not_known, end, and_more;
char w_str[W_SIZE], s_str[W_SIZE], g_str[W_SIZE], d_str[W_SIZE];
uint32_t no;

static uint8_t wn;

/* Line 7250: the next word of z_str goes to w_str. No word: end = 1. */
static void next(void)
{
    uint8_t n, len;

    w_str[0] = 0;
    n = 0;
    while (z_str[n] == ' ')
        ++n;
    if (!z_str[n]) {
        end = 1;
        return;
    }
    z_char(' ');
    z_cut(n);
    /* Copies the word up to the space. */
    for (len = 0; z_str[len] != ' '; ++len)
        w_str[len] = z_str[len];
    w_str[len] = 0;
    z_cut(len + 1);
}

/* Line 7210: looks for w_str in the words of its first letter. */
static void look_up(void)
{
    char x[W_SIZE];

    restore(FIRST_WORDS + (uint8_t)w_str[0]);
    do {
        wn = read_word(x);
        if (!strcmp(w_str, x)) {
            if (!strcmp(x, "AND")) {
                strcpy(s_str, z_str);
                and_more = 1;
                end = 1;
            }
            return;
        }
    } while (strcmp(x, "z"));
    not_known = 1;
}

static uint8_t next_known(void)
{
    next();
    if (end)
        return 0;
    look_up();
    return !end && !not_known;
}

void parse(void)
{
    do {
        if (!and_more)
            input();
        and_more = 0;
    } while (!z_str[0]);

    vn = not_known = end = nn = n2n = p1n = p2n = a1n = 0;
    d_str[0] = g_str[0] = 0;
    do {
        if (!next_known())
            return;
    } while (wn == W_GO);
    vn = wn;
    if (wn > W_LAST_VERB) {
        not_known = 1;
        return;
    }

    for (;;) {                          /* line 7080 */
        if (!next_known())
            return;
        if (wn < W_LAST_VERB) {
            not_known = 1;
            return;
        }
        if (wn < 170) {
            strcpy(d_str, w_str);
            nn = wn;
            break;
        }
        if (wn >= 200)
            p1n = wn;
        else
            a1n = wn;
    }

    for (;;) {                          /* line 7140 */
        if (!next_known())
            return;
        if (wn == W_VERB_IN)
            wn = W_IN;
        if (wn < W_LAST_VERB) {
            not_known = 1;
            return;
        }
        if (wn < 170) {
            strcpy(g_str, w_str);
            n2n = wn;
            return;
        }
        if (wn >= 200)
            p2n = wn;
    }
}

void number(void)
{
    const char *p = w_str;

    no = NO_NUMBER;
    if (!*p)
        return;
    while (*p)
        if (*p < '0' || *p++ > '9')
            return;
    no = 0;
    for (p = w_str; *p; ++p)
        if (no < 1000000UL)             /* more is no number of the game */
            no = no * 10 + (*p - '0');
}
