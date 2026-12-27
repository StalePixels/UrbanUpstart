/* The way from the pictures to the sound of a scene, which is in bank game. */
#include "mem/mem.h"
#include "uu.h"
#include "game/game.h"

uint8_t scene_sound(uint8_t scene, uint8_t step)
{
    return (uint8_t)(uint16_t)sp_far16_ptr(scene_step, (void *)(((uint16_t)scene << 8) | step), PAGE_GAME);
}
