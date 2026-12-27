/* The pictures in the NEX file, after the program and before the data of
 * SPO/OGE (tools/pics.py). They end with a table of places, 4 bytes for each
 * location from 0. A place is an offset from the start of SPO/OGE's data, so it
 * is negative. A picture has a header, then one stream for each 8K page of Layer
 * 2, from the top. The header is the palette, 512 bytes in the 9-bit form, then
 * the length of each stream, 2 bytes. A stream is zx7, or the pixels as they
 * are when bit 15 of its length is set. */
#include <string.h>
#include <arch/zxn.h>
#include "file/file.h"
#include "mem/mem.h"
#include "layer2/layer2.h"
#include "palette/palette.h"
#include "pics/inside.h"

#define PALETTE   512
#define PLAIN     0x8000
#define TABLE     (4UL * (LOCATIONS + 1))

static uint16_t lengths[6];

/* Reads `size` bytes into a page, through FILE_BUF. */
static void page_read(uint8_t page, uint16_t size)
{
    uint8_t *p = SP_PTR(0x6000);
    uint16_t n;

    while (size) {
        n = size > FILE_BUF_SIZE ? FILE_BUF_SIZE : size;
        sp_nex_data_read(SP_PTR(FILE_BUF), n);
        ZXN_WRITE_MMU3(page);
        memcpy(p, SP_PTR(FILE_BUF), n);
        window_close();
        p += n;
        size -= n;
    }
}

void file_load(uint8_t picture, uint8_t streams)
{
    uint8_t i;
    const uint16_t *length = lengths;

    sp_nex_data_open();
    sp_nex_data_seek((uint16_t)picture * 4 - TABLE);
    sp_nex_data_read(SP_PTR(FILE_BUF), 4);
    sp_nex_data_seek(*(uint32_t *)SP_PTR(FILE_BUF));
    page_read(PAGE_HEADER, PALETTE + streams * 2);
    memcpy(lengths, SP_PTR(FILE_BUF + PALETTE), sizeof(lengths));
    for (i = 0; i != streams; ++i)
        page_read(PAGE_STREAMS + i, *length++ & ~PLAIN);
}

void file_unpack(uint8_t streams)
{
    uint8_t i;
    const uint16_t *length = lengths;

    for (i = 0; i != streams; ++i, ++length) {
        if (*length & PLAIN) {
            ZXN_WRITE_MMU2(PAGE_STREAMS + i);
            l2_map(i);
            memcpy(SP_PTR(0x6000), SP_PTR(0x4000), *length & ~PLAIN);
        } else {
            ZXN_WRITE_MMU3(PAGE_STREAMS + i);
            sp_l2_256_zx7_load_page(i, SP_PTR(0x6000));
        }
        window_close();
    }
}

void file_palette(void)
{
    ZXN_WRITE_MMU3(PAGE_HEADER);
    sp_pal_9bit_load(RPC_SELECT_LAYER_2_PALETTE_0, 0, SP_PTR(0x6000), 0);
    window_close();
}
