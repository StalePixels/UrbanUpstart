#include "uu.h"

uu_state_t uu;

char sav_name[] = "URBANUPS.SAV";

/* The marker is stored inverted, so that only the state block itself holds it. */
static const uint8_t marker[8] = {
    'U' ^ 0xFF, 'U' ^ 0xFF, 'S' ^ 0xFF, 'T' ^ 0xFF,
    'A' ^ 0xFF, 'T' ^ 0xFF, 'E' ^ 0xFF, 0xFF
};

void state_init(void)
{
    uint8_t i;

    for (i = 0; i != 8; ++i)
        uu.marker[i] = (char)(marker[i] ^ 0xFF);
}
