/*
 * pics.h - the pictures on Layer 2: locations and scenes.
 *
 * The functions are in main memory and can be called from any bank. The
 * work is in the pics bank. The TAP must be in RAM (uu.h) before any call.
 * Interrupts must be off: MMU2 and MMU3 change during a call, and are put
 * back. A call uses FILE_BUF.
 */

#ifndef PICS_H
#define PICS_H

#include <stdint.h>

/* The scenes that recolour the picture. They change colours only: the next
 * pics_show or pics_toggle puts the colours of its picture back.
 * PICS_TAKEOFF_CRASH goes on from the colours of PICS_TAKEOFF_WIN. */
#define PICS_DEATH          0
#define PICS_ARREST         1
#define PICS_TAKEOFF_WIN    2
#define PICS_TAKEOFF_CRASH  3

/* Shows the picture of a location, 1 to 100, in the current mode, and sets
 * the border to the colour that the original gives it. A location without a
 * picture in the original leaves the screen as it is. An enhanced picture
 * that is not on the card shows as the original one. */
void pics_show(uint8_t location);

/* Changes between the original and the enhanced pictures, and shows the
 * current picture again. */
void pics_toggle(void);

/* Plays the recolouring of a scene, PICS_*, over the current picture, with
 * scene_sound after each step. Returns when it is done. */
void pics_scene(uint8_t scene);

#endif
