/* Urban Upstart enhancer: start-up. The program runs with interrupts off. */
#include <arch/zxn.h>
#include <intrinsic.h>

#include "mem/mem.h"
#include "spooge.h"
#include "uu.h"

/* The whole TAP, for tap_byte and tap_read. */
static orig_read_t tap = { 0, 0, TAP_SIZE, TAP_PAGE, 0 };

int main(void)
{
    intrinsic_di();
    ZXN_NEXTREG(REG_TURBO_MODE, __RTM_28MHZ);
    state_init();
    sp_far8(boot_run, SPO_PAGE_BOOT);
    /* boot_run has checked the TAP, so only the card can fail here. */
    while (sp_far8_ptr(orig_read, &tap, SPO_PAGE_DISK) != SPO_OK)
        ;
    screen_init();
    sp_far16(game_run, PAGE_GAME);
    return 0;
}
