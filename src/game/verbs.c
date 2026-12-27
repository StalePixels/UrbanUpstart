/* The rules of the verbs, lines 800 to 4540. Each leaves its reply in z_str. The
 * faults of the original are kept. */
#include <string.h>

#include "pics/pics.h"
#include "game/game.h"

#define TUNE        TAP_CODE(49560)     /* pairs: sixths of a second, semitones */
#define TUNE_NOTES  48

/* RND > x, as a comparison of rnd(). */
#define RND_OVER_0_4  26214
#define RND_OVER_0_7  45875

/* The ROM's sequence. The first seed is 0. */
uint16_t rnd(void)
{
    uint32_t n = (uint32_t)uu.seed + 1;

    n = n * 75 % 65537UL - 1;
    uu.seed = (uint16_t)n;
    return uu.seed;
}

static void moved_to(uint8_t pos)
{
    uu.pos = pos;
    FLAG(F_MOVED) = 1;
}

/* z_str = "You ... the" and the object's name. */
static void say_object(uint16_t line, uint8_t object)
{
    say(line, 0);
    z_object(object);
}

/* z_str = "You don't have " and "one" or "any". */
static void say_any(uint16_t line, uint8_t object)
{
    say(line, 0);
    z_any(object);
}

static uint8_t in_street(void)
{
    return DATA(13) == 1 || DATA(13) == 2;
}

static void go(void)
{
    uint8_t n, pos, more;

    pos = uu.pos;
    if (vn == 40 && pos == 51 && FLAG(O_TAPE)) {
        say(800, 0);
        return;
    }
    if (pos == 39 && vn == 34 && FLAG(F_WORN) != O_COAT) {
        say(805, 0);
        moved_to(29);
        return;
    }
    if ((vn == 41 && pos == 22 && FLAG(F_DOOR)) || (vn == 40 && pos == 96 && FLAG(F_RUSTY))) {
        /* The test for the rusty door names location 86, so the reply is
         * always about the front door. */
        n = FLAG(pos == 86 ? F_RUSTY : F_DOOR);
        say(810, 0);
        if (n == 1 || n == 2)
            z_lit(810, n);
        return;
    }
    /* No verb: line 820 reads a byte before the record, which is 0. */
    if (!vn || !DATA(vn - 33)) {
        more = rnd() > RND_OVER_0_7;
        say(820, 0);
        if (more)
            z_lit(820, 1);
        return;
    }
    say(830, 0);
    z_direction(vn - 33);
    switch (vn) {
    case 34: pos += 10; break;
    case 35: pos -= 10; break;
    case 36: --pos; break;
    case 37: ++pos; break;
    case 38:
    case 39: pos += DATA(9) - 10; break;
    default: pos += DATA(10) - 10;
    }
    moved_to(pos);
}

/* It sets no reply, so line 600 prints the words that the parser left. */
static void inventory(void)
{
    char rest[W_SIZE];
    uint8_t n, any;

    strcpy(rest, z_str);
    say(1100, 0);
    row_z(0, 1);
    any = 0;
    for (n = O_FIRST; n <= O_LAST; ++n) {
        if (FLAG(n) == HELD) {
            any = 1;
            z_article(n);
            row_z(0, 1);
            if (FLAG(F_WORN) == n) {
                say(1100, 1);
                row_z(3, 1);
            }
        }
    }
    if (!any) {
        say(1110, 0);
        row_z(0, 1);
    }
    z_text(rest);
}

static void score(void)
{
    uint8_t n, points;

    points = 0;
    for (n = O_FIRST; n <= O_LAST; ++n)
        if (FLAG(n) != start_value(n))
            ++points;
    say(1210, 0);
    z_number(points);
    z_lit(1210, 1);
}

static void wait(void)
{
    uint16_t r = rnd();

    say(1600, 0);
    if (uu.pos != 81 || r > RND_OVER_0_4)
        return;
    pr();
    say(1610, 0);
    moved_to(82);
}

static void listen(void)
{
    uint8_t n;
    uint16_t note;

    if (uu.pos != 64) {
        say(1800, 0);
        return;
    }
    say(1810, 0);
    pr();
    note = TUNE;
    for (n = 0; n != TUNE_NOTES; ++n) {
        beep(tap_byte(note) * 10, tap_byte(note + 1), 4);
        note += 2;
    }
    say(1810, 1);
}

static void take_off(void);

static void take(void)
{
    uint8_t n, any;

    if (p1n == W_OFF) {
        take_off();
        return;
    }
    if (nn) {
        if (nn > O_LAST) {
            say(2820, 0);
            return;
        }
        if (nn == O_KEY && FLAG(nn) != uu.pos && a1n != W_LARGE)
            nn = O_SMALL_KEY;
        if (FLAG(nn) != uu.pos || uu.ca >= 9) {
            say(2825, 0);
            if (uu.ca >= 9)
                z_lit(2825, 1);
            return;
        }
        say_object(2830, nn);
        ++uu.ca;
        FLAG(nn) = HELD;
        return;
    }
    any = 0;
    for (n = O_FIRST; n <= O_LAST; ++n) {
        if (FLAG(n) == uu.pos && uu.ca <= 8) {
            FLAG(n) = HELD;
            say_object(2850, n);
            pr();
            ++uu.ca;
            any = 1;
        }
    }
    z_clear();
    if (!any)
        z_lit(2860, 0);
}

static void drop(void)
{
    uint8_t n, any;

    if (p1n == W_ALL) {
        any = 0;
        for (n = O_FIRST; n <= O_LAST; ++n) {
            if (FLAG(n) == HELD && FLAG(F_WORN) != n) {
                FLAG(n) = uu.pos;
                any = 1;
                say_object(2950, n);
                --uu.ca;
                pr();
            }
        }
        z_clear();
        if (!any) {
            z_lit(2960, 1);
            return;
        }
    } else {
        if (!nn) {
            say(2905, 0);
            return;
        }
        if (nn > O_LAST) {
            say(2920, 0);
            return;
        }
        if (FLAG(nn) != HELD) {
            say_any(2930, nn);
            return;
        }
        if (nn == FLAG(F_WORN)) {
            say(2935, 0);
            return;
        }
        say_object(2940, nn);
        --uu.ca;
        FLAG(nn) = uu.pos;
    }
    FLAG(F_CHARGE) = in_street() ? 2 : 0;
}

static void examine(void)
{
    if (!nn) {
        say(3000, 0);
        return;
    }
    if (nn <= O_LAST) {
        if (FLAG(nn) != HELD) {
            say_any(3050, nn);
        } else if (nn == O_LETTER && FLAG(O_CARD) == NOWHERE) {
            say(3051, 0);
            FLAG(O_CARD) = uu.pos;
        } else if (nn == O_PAPERS) {
            say(3052, 0);
        } else if (nn == O_BOOK) {
            say(3053, 0);
        } else {
            say(3060, 0);
        }
        return;
    }
    if (nn != DATA(11) && nn != DATA(12) && nn != W_DOOR && (nn != 121 || uu.pos != 73)) {
        say(3020, 0);
        return;
    }
    switch (nn) {
    case W_DOOR:
        say(3025, 0);
        return;
    case 140:
        if (FLAG(O_LETTER) == NOWHERE) {
            say(3035, 0);
            FLAG(O_LETTER) = uu.pos;
            return;
        }
        break;
    case 141:
    case 142:
    case 143:
        say(3036 + (nn - 141), 0);
        return;
    case 144:
        if (FLAG(O_SUIT) == NOWHERE) {
            say(3039, 0);
            FLAG(O_SUIT) = uu.pos;
            return;
        }
        break;
    case 145:
    case 146:
    case 147:
        say(3040, 0);
        return;
    case 150:
        say(3041, 0);
        return;
    case 151:
    case 152:
    case 153:
    case 154:
        FLAG(F_CHARGE) = 3;
        break;
    case 155:
    case 156:
    case 157:
        say(3043 + (nn - 155), 0);
        return;
    }
    say(3049, 0);
}

static void read_it(void)
{
    if (nn == 155 || nn == 143 || nn == O_LETTER) {
        examine();
    } else if ((nn != O_BOOK && FLAG(O_BOOK)) && (nn != 124 || uu.pos != 45)) {
        say(4110, 0);
    } else if ((!nn || nn == O_BOOK) && FLAG(O_BOOK) == HELD) {
        FLAG(F_BOOK) = 1;
        say(4120, 0);
    } else {
        say(4130, 0);
    }
}

static void open_box(void)
{
    if (FLAG(nn) != HELD) {
        say(3180, 0);
    } else if (FLAG(O_BOOTS) != NOWHERE) {
        say(3181, 0);
    } else if (p2n != W_WITH) {
        say(3182, 0);
    } else if (n2n != O_SCISSORS) {
        say(3184, 0);
    } else if (FLAG(n2n) != HELD) {
        say(3186, 0);
    } else {
        say(3188, 0);
        FLAG(O_BOOTS) = uu.pos;
    }
}

static void open(void)
{
    uint8_t door;

    if (nn == O_BOOK) {
        read_it();
        return;
    }
    if (nn == O_BOX) {
        open_box();
        return;
    }
    if (nn == O_LETTER) {
        examine();
        return;
    }
    if (nn == O_UMBRELLA && FLAG(nn) == HELD) {
        say(3107, 0);
        FLAG(F_UMBRELLA) = 1;
        return;
    }
    if ((nn == 125 || !nn) && uu.pos == 12) {
        if (FLAG(O_LAGER) != NOWHERE) {
            say(3190, 0);
        } else {
            say(3195, 0);
            FLAG(O_LAGER) = 12;
        }
        return;
    }
    if (DATA(13) == 10 && nn == W_DOOR) {
        say(3115, 0);
        return;
    }
    if ((uu.pos != 22 && uu.pos != 96) || (nn && nn != W_DOOR)) {
        say(3120, 0);
        return;
    }
    door = uu.pos == 96 ? F_RUSTY : F_DOOR;
    if (FLAG(door) == 2) {
        say(3140, 0);
    } else if (FLAG(door) == 1 && (door == F_DOOR || FLAG(F_STRONG))) {
        say(3150, 0);
        FLAG(door) = 0;
    } else {
        z_clear();
        if (!FLAG(door))
            z_lit(3160, 0);
        if (door == F_RUSTY)
            z_lit(3160, 1);
    }
}

/* Line 3200 sets a reply for the wrong place or noun and goes on, so the lines
 * after it always replace that reply. */
static void unlock(void)
{
    if (uu.pos != 22 || FLAG(F_DOOR) != 2) {
        say(3210, 0);
    } else if (FLAG(O_KEY) != HELD) {
        say(3220, 0);
    } else {
        say(3230, 0);
        FLAG(F_DOOR) = 1;
    }
}

static void wear(void)
{
    uint8_t object = nn;

    if (!object) {
        say(3400, 0);
    } else if ((object <= 102 && object != O_FIRST && object != O_SUIT && object != O_COAT) ||
               object == O_SCISSORS || (object > 105 && object != O_HAT)) {
        say(3402, 0);
    } else if (FLAG(object) != HELD) {
        say_any(3405, object);
    } else if (object == FLAG(F_WORN)) {
        say(3410, 0);
    } else {
        FLAG(F_WORN) = object;
        say_object(3420, object);
    }
}

/* Lines 4400 to 4430: the end of the game, won or lost. */
static void fly(void)
{
    uint8_t n;
    uint32_t pitch;

    if (!FLAG(F_ENGINE)) {
        say(4400, 0);
        return;
    }
    FLAG(F_OVER) = 1;
    say(4420, 0);
    pr();
    pics_scene(PICS_TAKEOFF_WIN);
    if (!FLAG(F_BOOK) || FLAG(F_WORN) != O_SUIT) {
        say(4420, 1);
        pr();
        pics_scene(PICS_TAKEOFF_CRASH);
        say(4420, 3);
        return;
    }
    say(4430, 0);
    pr();
    for (n = 0; n != 50; ++n) {
        pitch = (uint32_t)rnd() * 50;
        beep_fraction(3, (uint8_t)(pitch >> 16), (uint8_t)(pitch >> 8), 4);
    }
    say(4430, 1);
}

static void take_off(void)
{
    if (uu.pos == 98 && !nn) {
        fly();
    } else if (nn < O_FIRST || nn > O_HAT) {
        say(3505, 0);
    } else if (FLAG(F_WORN) != nn) {
        say(3510, 0);
    } else {
        say_object(3520, nn);
        FLAG(F_WORN) = 0;
    }
}

/* The first test names 79 for the airport officer, who is at 89. */
static void kill(void)
{
    if (uu.pos != 81 && uu.pos != 79 && uu.pos != 36) {
        say(3600, 0);
    } else if (uu.pos == 81) {
        say(3610, 0);
        moved_to(91);
    } else {
        say(3640, 0);
        FLAG(F_INJURY) = 6;
    }
}

static void cross(void)
{
    if (uu.pos != 74 && uu.pos != 85 && uu.pos != 86) {
        say(3700, 0);
    } else if (uu.pos != 86) {
        say(3710, 0);
    } else {
        say(3720, 0);
        moved_to(96);
    }
}

static void put(void)
{
    if (!nn || nn == W_ALL) {
        say(3800, 0);
        return;
    }
    if (p1n == W_ON && !n2n) {
        wear();
        return;
    }
    if (!n2n || n2n == W_ALL || (p2n != W_IN && p2n != W_ON)) {
        say(3810, 0);
        return;
    }
    if (uu.pos == 98) {
        if ((a1n != W_SMALL || FLAG(O_SMALL_KEY)) && (nn == O_KEY || nn == O_SMALL_KEY)) {
            say(3817, a1n == W_LARGE ? 0 : 1);
            z_lit(3817, 2);
            return;
        }
        if (FLAG(O_SMALL_KEY) == HELD && nn == O_SMALL_KEY && p2n == W_IN && n2n == 157) {
            say(3820, 0);
            FLAG(O_SMALL_KEY) = NOWHERE;
            FLAG(F_ENGINE) = 1;
            return;
        }
    }
    if (FLAG(O_TRAP) == HELD && FLAG(O_CHEESE) == HELD && nn == O_CHEESE && p2n == W_IN && n2n == O_TRAP) {
        say(3830, 0);
        FLAG(O_CHEESE) = NOWHERE;
        FLAG(F_BAIT) = 1;
    } else if (nn < O_FIRST || nn > O_LAST) {
        say(3840, 0);
    } else if (FLAG(nn) != HELD) {
        say_any(3850, nn);
    } else {
        say(3860, 0);
    }
}

static void eat(void)
{
    if (FLAG(O_CHEESE) && FLAG(O_FOOD)) {
        say(3900, 0);
    } else if (nn != O_CHEESE && nn != O_FOOD) {
        say(3910, 0);
    } else if (FLAG(nn) != HELD) {
        say(3920, 0);
    } else {
        say_object(3930, nn);
        FLAG(nn) = NOWHERE;
        FLAG(F_STRONG) = nn == O_FOOD;
        --uu.ca;
        if (nn == O_CHEESE) {
            z_lit(3930, 1);
            FLAG(F_INJURY) = 4;
        }
    }
}

static void drink(void)
{
    if (FLAG(O_MILK) && FLAG(O_LAGER)) {
        say(4000, 0);
    } else if (nn != O_MILK && nn != O_LAGER) {
        say(4010, 0);
    } else if (FLAG(nn) != HELD) {
        say(4020, 0);
    } else {
        say_object(4030, nn);
        FLAG(nn) = NOWHERE;
        --uu.ca;
        if (nn == O_MILK) {
            FLAG(F_STRONG) = 1;
            return;
        }
        z_lit(4050, 0);
        pr();
        say(4050, 1);
        FLAG(F_INJURY) = 3;
    }
}

static void give(void)
{
    uint8_t n;

    if (!n2n)
        p2n = W_TO;
    if (p2n == W_TO) {
        n = nn;
        nn = n2n;
        n2n = n;
        strcpy(g_str, d_str);
    }
    if (uu.pos != 81 && uu.pos != 89 && uu.pos != 36) {
        say(4215, 0);
    } else if (nn < 145 || nn > 147) {
        say(4220, 0);
    } else if (n2n > O_LAST || n2n < O_FIRST) {
        say(4225, 0);
    } else if (FLAG(n2n) != HELD) {
        say_any(4230, n2n);
    } else if (nn == 146 && n2n == O_PAPERS && uu.pos == 89) {
        say(4240, 0);
        FLAG(F_PAPERS) = 1;
    } else if (nn == 146 && n2n == O_FIVER && uu.pos == 89 && FLAG(F_PAPERS) == 1) {
        say(4250, 0);
        --uu.ca;
        FLAG(O_FIVER) = NOWHERE;
        moved_to(88);
    } else if (nn == 147 && uu.pos == 36 && (n2n == O_LAGER || n2n == O_FIVER)) {
        say(4260, 0);
        z_text(g_str);
        FLAG(66) = 10;
        FLAG(n2n) = NOWHERE;
        --uu.ca;
    } else if (nn == 145 || uu.pos == 81) {
        say(4270, 0);
    } else {
        say(4280, 0);
    }
}

static void dial(void)
{
    if (uu.pos != 72 || nn) {
        say(4300, 0);
    } else if (no == 77722UL) {
        say(4310, 0);
    } else if (no == 999) {
        say(4320, 0);
        FLAG(F_CHARGE) = 3;
    } else {
        say(4330, 0);
        z_number(3 + (uint16_t)(((uint32_t)rnd() * 2) >> 16));
        z_lit(4330, 1);
        z_number((uint16_t)(((uint32_t)rnd() * 60) >> 16));
        z_lit(4330, 2);
        if (no == 54321UL)
            z_lit(4330, 3);
    }
}

static void insert(void)
{
    if (nn != O_CARD || uu.pos != 44) {
        put();
        return;
    }
    if (FLAG(O_CARD) != HELD) {
        say(4505, 0);
        return;
    }
    --uu.ca;
    say(4510, 0);
    pr();
    parse();
    number();
    if (no != 1001) {
        say(4510, 1);
        FLAG(O_CARD) = uu.pos;
        return;
    }
    say(4520, 0);
    FLAG(O_CARD) = 44;
    if (FLAG(O_FIVER) == NOWHERE) {
        z_lit(4520, 1);
        FLAG(O_FIVER) = 44;
    } else {
        z_lit(4520, 2);
    }
}

void verb(void)
{
    switch (vn) {
    case 42:
        say(1000, 0);
        pr();
        FLAG(F_MOVED) = 1;
        break;
    case 43: inventory(); break;
    case 45:
        FLAG(F_OVER) = 1;               /* and the score */
    case 44: score(); break;
    case 46: say(1400, 0); break;
    case 48: wait(); break;
    case 49:
        FLAG(F_CHARGE) = 6;
        say(1700, 0);
        break;
    case 50: listen(); break;
    case 60: take(); break;
    case 61: drop(); break;
    case 62: examine(); break;
    case 63: open(); break;
    case 64: unlock(); break;
    case 66: wear(); break;
    case 68: kill(); break;
    case 69: cross(); break;
    case 70: put(); break;
    case 71: eat(); break;
    case 72: drink(); break;
    case 73: read_it(); break;
    case 74: give(); break;
    case 75: dial(); break;
    case 77: insert(); break;
    default: go();
    }
}
