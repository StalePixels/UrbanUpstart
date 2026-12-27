/* The way into the pics bank, in main memory. */
#include "mem/mem.h"
#include "pics/pics.h"
#include "pics/inside.h"

void pics_show(uint8_t location)
{
    sp_far16_u8(show_location, location, PAGE_PICS);
}

void pics_toggle(void)
{
    sp_far16(show_toggle, PAGE_PICS);
}

void pics_scene(uint8_t scene)
{
    sp_far16_u8(scene_play, scene, PAGE_PICS);
}
