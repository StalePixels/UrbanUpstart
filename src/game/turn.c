/* The title, the turn loop, and the ends of a game: lines 50 to 790 and 6200
 * to 6620. */
#include <errno.h>
#include <string.h>
#include <arch/zxn.h>
#include <arch/zxn/esxdos.h>

#include "mem/mem.h"
#include "tilemap/tilemap.h"
#include "pics/pics.h"
#include "game/game.h"

#define PROMPT         TAP_BASIC(47878)     /* 32 characters: a saved variable */
#define INTRO          TAP_CODE(49108)
#define INTRO_END      TAP_CODE(49560)
#define START_VALUES   TAP_CODE(49002)
#define RECORDS        TAP_CODE(49760)      /* 8 bytes for each location */
#define DIVIDER        TAP_CODE(65496)
#define ROW_PROMPT     23

/* RND > x, as a comparison of rnd(). */
#define RND_OVER_0_6   39321
#define RND_OVER_0_9   58982

#define V_LOOK   42
#define V_SAVE   51
#define V_LOAD   52
#define V_DIAL   75

/* What comes after a turn. */
#define NEXT_LOCATION  0                    /* line 100 */
#define NEXT_TURN      1                    /* line 200 */
#define NEXT_INPUT     2                    /* line 300 */
#define NEXT_GAME      3                    /* line 90 */

uint8_t start_value(uint8_t flag)
{
    return tap_byte(START_VALUES + (flag - FLAG_FIRST));
}

static void loading(void)
{
    uint8_t n;

    screen_fill(0, ROWS, A_CLEAR);
    for (n = 0; n != COLS; ++n)
        sp_tmap_blank(ROW(ROW_PROMPT), COL(n), 1, tap_byte(PROMPT + n), A_PROMPT);
    uu.stage = STAGE_TITLE;
    key_wait();
}

/* Lines 50 to 65: each character comes with a noise, then the text fades. */
static void title(void)
{
    uint8_t row, col, c, n;
    uint16_t at;
    uint8_t *p;

    screen_fill(0, ROWS, A_TEXT);
    uu.stage = STAGE_BUSY;
    noise_count = 25;
    row = 0;
    col = 0;
    for (at = INTRO; at != INTRO_END; ++at) {
        c = tap_byte(at);
        if (c < ' ') {
            beep(12, 12, 4);
            ++row;
            col = 0;
            continue;
        }
        if (col == COLS) {
            ++row;
            col = 0;
        }
        sp_tmap_blank(ROW(row), COL(col), 1, T_SOLID, A_BLOCK);
        noise(3);
        sp_tmap_blank(ROW(row), COL(col), 1, c, A_TEXT);
        ++col;
    }
    say(50, 0);
    screen_text(ROW_INPUT, 9, z_str, A_TEXT);
    uu.stage = STAGE_TITLE;
    key_wait();
    uu.stage = STAGE_BUSY;
    noise_count = 50;
    for (n = 1; n != 9; ++n) {
        p = SP_PTR(TMAP_DEFS);
        do {
            *p++ >>= 1;
        } while (p != SP_PTR(TMAP_DEFS + 256 * 8));
        beep(6, 48 - 6 * n, 9);
    }
    screen_fill(0, ROWS, A_TEXT);
    screen_fill(0, PIC_ROWS, A_CLEAR);
    screen_font();
    tap_read(DIVIDER, SP_PTR(TMAP_DEFS + T_DIVIDER * 8), 8);
    sp_tmap_blank(ROW(ROW_DIVIDER), COL(0), COLS, T_DIVIDER, A_DIVIDER);
}

static void new_game(void)
{
    uint8_t n;

    for (n = 0; n != FLAG_COUNT; ++n)
        uu.flags[n] = start_value(FLAG_FIRST + n);
    vn = 0;
    uu.ca = 0;
    uu.pos = 11;
    and_more = 0;
}

/* The routine at 49728: the exits as eight bytes, then five of the record. */
static void unpack(void)
{
    uint16_t at = RECORDS + (uint16_t)uu.pos * 8;
    uint8_t n, exits;

    exits = tap_byte(at);
    for (n = 0; n != 8; ++n) {
        uu.room[n] = exits >> 7;
        exits <<= 1;
    }
    tap_read(at + 1, uu.room + 8, 5);
}

/* Lines 100 to 106. */
static void location(void)
{
    char text[128];
    uint8_t n, any;

    unpack();
    if (vn != V_LOOK)
        pics_show(uu.pos);
    restore(9800 + uu.pos);
    read_z();
    strcpy(text, z_str);
    say(101, 0);
    z_text(text);
    pr();

    say(102, 0);
    any = 0;
    for (n = 1; n != 7; ++n) {
        if (DATA(n)) {
            z_direction(n);
            z_char(' ');
            any = 1;
        }
    }
    if (any)
        pr();

    say(104, 0);
    row_z(0, 1);
    any = 0;
    for (n = O_FIRST; n <= O_LAST; ++n) {
        if (FLAG(n) == uu.pos) {
            z_article(n);
            row_z(8, 1);
            any = 1;
        }
    }
    if (!any) {
        say(105, 0);
        row_z(8, 0);
    }
    scroll();
    scroll();
    FLAG(F_MOVED) = 0;
}

/* Lines 6200 to 6240. */
static void ambulance(void)
{
    pics_scene(PICS_DEATH);
    siren();
    if (vn == V_LOOK)
        vn = 0;
    say(6230, 0);
    pr();
    FLAG(F_INJURY) = 0;
    FLAG(F_MOVED) = 1;
    uu.pos = 29;
    if (FLAG(O_COAT))
        FLAG(O_COAT) = 9;
}

/* Lines 6420 and 6430. */
static void police(void)
{
    uint8_t charge;

    siren();
    if (vn == V_LOOK)
        vn = 0;
    pics_scene(PICS_ARREST);
    uu.pos = 91;
    charge = FLAG(F_CHARGE);
    FLAG(F_CHARGE) = 0;
    say(6430, 0);
    if (charge <= 6)
        z_lit(6430, charge);
    pr();
    say(6430, 7);
    pr();
    FLAG(F_MOVED) = 1;
}

static void print(uint16_t line)
{
    say(line, 0);
    pr();
}

/* Lines 200 to 280. Returns 1 when the player is injured. */
static uint8_t hazards(void)
{
    uint8_t zone, count, cats;

    zone = DATA(13);
    count = 0;
    if (zone < 10 && zone) {
        count = FLAG(60 + zone);
        if (count != 255)
            ++count;
        FLAG(60 + zone) = count;
    }

    cats = rnd() > RND_OVER_0_6;
    if (FLAG(93) == HELD && cats)
        print(210);
    if (FLAG(O_FIRST) == HELD && uu.pos != 29) {
        print(240);
        if (rnd() > RND_OVER_0_9) {
            say(240, 1);
            pr();
            FLAG(F_INJURY) = 1;
        }
    }
    if (uu.pos == 36 && count < 3) {
        say(250, 0);
        if (count)
            z_lit(250, count);
        pr();
        if (count >= 2)
            FLAG(F_INJURY) = 1;
    }
    if (zone == 7 && (!FLAG(F_BAIT) || (FLAG(O_TRAP) != 94 && FLAG(O_TRAP) != 84))) {
        z_clear();
        if (count >= 1 && count <= 3)
            z_lit(260, count - 1);
        pr();
        if (count == 3)
            FLAG(F_INJURY) = 1;
    }
    if (zone == 8 && (!FLAG(F_UMBRELLA) || FLAG(O_UMBRELLA))) {
        say(270, 0);
        if (count >= 2)
            z_lit(270, 1);
        z_lit(270, 2);
        if (count == 3) {
            z_lit(270, 3);
            FLAG(F_INJURY) = 1;
        }
        pr();
    }
    if (zone == 9 && FLAG(F_WORN) != O_BOOTS) {
        say(280, 0);
        if (count == 3) {
            z_lit(280, 1);
            FLAG(F_INJURY) = 1;
        }
        pr();
    }
    return FLAG(F_INJURY);
}

/* Lines 750 to 790, with a file in place of the tape. */
static uint8_t save(void)
{
    uint8_t file;

    FLAG(F_SAVE_POS) = uu.pos;
    FLAG(F_SAVE_CA) = uu.ca;
    errno = 0;
    file = esx_f_open(sav_name, ESX_MODE_W | ESX_MODE_OPEN_CREAT_TRUNC);
    if (!errno) {
        esx_f_write(file, uu.flags, FLAG_COUNT);
        esx_f_close(file);
    }
    print(errno ? 790 : 770);
    return NEXT_INPUT;
}

static uint8_t load(void)
{
    uint8_t file, pos;

    errno = 0;
    file = esx_f_open(sav_name, ESX_MODE_R | ESX_MODE_OPEN_EXIST);
    if (!errno) {
        esx_f_read(file, uu.flags, FLAG_COUNT);
        esx_f_close(file);
        pos = FLAG(F_SAVE_POS);
        if (!errno && pos && pos < 101) {
            uu.pos = pos;
            uu.ca = FLAG(F_SAVE_CA);
            print(780);
            return NEXT_LOCATION;
        }
    }
    print(790);
    return NEXT_GAME;
}

/* Lines 710 to 740. */
static void another_go(void)
{
    uint8_t k;

    FLAG(F_OVER) = 0;
    print(710);
    uu.stage = STAGE_AGAIN;
    while ((k = key_wait()) == KEY_GRAPH)
        pics_toggle();
    uu.stage = STAGE_BUSY;
    if (k != 'y' && k != 'Y') {
        ZXN_WRITE_REG(REG_RESET, RR_SOFT_RESET);
        for (;;)
            ;
    }
    say(730, 1);
    pr();
}

/* Lines 300 to 700. */
static uint8_t command(void)
{
    uint8_t dialled, naked;

    if (and_more) {
        z_clear();
        z_text(s_str);
    }
    parse();
    if (vn == V_SAVE)
        return save();
    if (vn == V_LOAD)
        return load();
    dialled = 0;
    if (vn == V_DIAL) {
        not_known = 1;
        number();
        dialled = no != NO_NUMBER;
    }
    if (not_known && !dialled) {
        say(330, 0);
        if (!end)
            z_text(w_str);
        pr();
        return NEXT_TURN;
    }
    if (nn == O_KEY && a1n == W_SMALL)
        nn = O_SMALL_KEY;
    verb();
    pr();
    naked = rnd() > RND_OVER_0_6;
    if (naked && !FLAG(F_WORN) && (DATA(13) == 1 || DATA(13) == 2))
        FLAG(F_CHARGE) = 1;
    if (FLAG(F_CHARGE))
        police();
    if (FLAG(F_INJURY))
        ambulance();
    if (FLAG(F_OVER)) {
        another_go();
        return NEXT_GAME;
    }
    return FLAG(F_MOVED) ? NEXT_LOCATION : NEXT_TURN;
}

void *game_run(void)
{
    uint8_t next;

    sound_init();
    loading();
    title();
    next = NEXT_GAME;
    for (;;) {
        if (next == NEXT_GAME) {
            new_game();
            next = NEXT_LOCATION;
        }
        if (next == NEXT_LOCATION)
            location();
        if (next != NEXT_INPUT && hazards()) {
            ambulance();
            next = NEXT_LOCATION;
            continue;
        }
        next = command();
    }
}
