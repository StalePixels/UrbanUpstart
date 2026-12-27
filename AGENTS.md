# UrbanUpstart

A mod for the ZX Spectrum Next of the Spectrum adventure Urban Upstart. The NEX downloads the original TAP and reads its texts, words, locations and pictures from it. The rules are our own C, with the original's logic. It is in C for z88dk with zsdcc, on the framework at `lib/gitinit2gameshit` (the `sp_` functions) and on SPO/OGE, the start-up that `spooge.py` made.

**Nothing of the original goes into git, the NEX or a release zip**: no code, no data, no text. `.gitignore` covers the TAP, what is taken out of it, and the finished loading screen. The masks, the palettes and the pictures of the locations are ours and are tracked.

## Where to read

- `src/uu.h`: the page plan, how to read the TAP, the screen, the state block.
- `src/game/game.h`: the interface of each file of the game.
- `src/spooge.h`, `src/disk/disk.h`: the memory plan, the results and the interface of SPO/OGE.
- `test/README.md`: the tests.
- `tools/art/README.md`: the design of the enhanced pictures.
- The framework's `README.md`, `docs/tools.md`, `docs/getting-started.md`, and the doc of each library folder. Read a folder's doc before you call its functions: it gives each function's arguments, the MMU slots and registers it changes, the library functions it calls, and where it may be linked.

## The program

### SPO/OGE

These files are as `spooge.py` made them. Do not edit them: the code of the game stays out of them.

| File | What it does |
|---|---|
| `src/boot/` | page `boot`: the start-up screen, the download, the check of the TAP |
| `src/disk/` | page `disk`: the TAP on the card, the loading screen; `far.c` is its part in main memory |
| `src/spooge.h` | the memory plan and the results |
| `spooge.mk` | the build rules |
| `tools/config.py`, `pack.py`, `pictures.py`, `masks.py` | the tools for `game.cfg`, `gfx/pictures.json` and the masks |

`game.cfg` has the title, the colours, the server, the TAP with its size and CRC32, and the place of the loading screen. `make` writes `src/config.h`, `src/disk/pics.h` and `src/disk/regions.h`. Do not edit them.

### The game's own part

| File | What it does |
|---|---|
| `src/main.c`, `src/state.c` | start-up, the state block, the name of the saved game |
| `src/tap.c` | `tap_byte`, `tap_read`: any bytes of the TAP, for code in any bank |
| `src/screen.c` | the tilemap, its colours and its font, which comes from the Next's ROM |
| `src/scene.c` | the way from bank `pics` to the sound of a scene |
| `src/pics/` | bank `pics`: the pictures of the locations |
| `src/game/turn.c` | bank `game`: title, turn loop, hazards, police, ambulance, SAVE and LOAD |
| `src/game/parse.c` | the parser |
| `src/game/verbs.c` | the rules of each verb, and the random sequence |
| `src/game/lit.c` | strings and DATA of the BASIC program in the TAP |
| `src/game/text.c` | the text rows |
| `src/game/input.c` | the keyboard, the input line and its history |
| `src/game/sound.c` | the beeper |

The program runs with interrupts off, at 28 MHz.

### Start-up

`boot_run` finds the TAP on the card or downloads it, checks it, and shows the loading screen on Layer 2. Then `main` reads the whole TAP into RAM with `orig_read`, and the game reads it there. `screen_init` leaves the tilemap clear, so the loading screen stays until the player presses a key.

### The rules

The code follows the lines of the original's BASIC program, and its comments give the line numbers. The faults of the original are kept. `say(line, k)` and `z_lit(line, k)` take string `k` of a BASIC line from the TAP; strings after `VAL` and `CODE` do not count. Never write a text of the game in our source.

`rnd()` is the ROM's sequence, from seed 0. The original evaluates `RND` in some conditions when the result cannot matter. `rnd()` is called there too, because each call moves the sequence.

`FN D` in the original, `DATA(n)` here, is the record of the location that was described last, not of the location in `uu.pos`.

### Keys

The input line has left and right, DELETE, and a history on up and down. GRAPH (CAPS SHIFT + 9) changes between the enhanced and the original pictures. The game starts with the enhanced ones.

### Files

The TAP is `URBANUPS.TAP` beside the NEX. SAVE writes the 53 bytes that the original writes to tape to `URBANUPS.SAV`.

## The pictures

Bank `pics` (`src/pics/`) draws the locations on Layer 2. `pics.h` has the functions for the rest of the program.

- **Original mode** (`draw.c`): reads a location's drawing commands from the TAP and draws them. Each pixel has a class (background, line, area, or paper colour drawn on an area) and a Spectrum colour. A fill stops at every pixel that is not background.
- **Enhanced mode** (`load.c`): reads the picture of the location from the NEX file and unpacks it to Layer 2.
- **Scenes** (`scene.c`): death, arrest and take-off change the pixels through a table of 256 values, row by row. An enhanced picture first changes to pixels that are their own `RRRGGGBB` colour.

The functions map Layer 2 or a page of a compressed picture in MMU2 and MMU3, so interrupts stay off during a call.

The pictures of the locations are not in `gfx/pictures.json`. A group there is a mask over a bitmap of the original, and the original has no bitmaps of its locations, only drawing commands. An enhanced picture is a whole picture of ours, with a palette of its own.

The game is one file: the program, then the pictures of the locations, then the data of SPO/OGE. The `Makefile` compresses `art/enhanced/NNN.png` with `tools/pics.py` and adds the result to the linked NEX, and `spooge.mk` adds the rest. `sp_nex_data_seek` counts from the start of SPO/OGE's data, so the places of the pictures are negative. `tools/pics.py` has the file format.

The loading screen is SPO/OGE's. `tools/art/loading.py` draws `art/loading/screen.png`, which has shapes of the original, so git ignores it. The mask and its palette are ours. To make them again, with the TAP in `original/`:

```
tools/masks.py palette loading art/loading/screen.png
tools/masks.py make loading
```

## How this project is built

- `Makefile` is the hand-written build. It includes `spooge.mk` and `banks.mk`.
- `banks.mk` belongs to `sp.py`. Do not edit it; run `sp.py` to change it.
- `src/main.lst` lists the files compiled into main memory. Each bank has
  `src/<bank>/<bank>.lst`. Paths in a `.lst` are relative to the `.lst`.
  A line `@path.lst` takes in another list; `sp.py lib add` writes one for a
  library function with a list of its own (the framework's docs/tools.md).
- A library function that both SPO/OGE and bank `pics` call is in `src/main.lst`.
- `make` builds `build/debug/UrbanUpstart.nex`. `make release` builds `build/release/UrbanUpstart.nex`,
  with zsdcc's slower, deeper register allocator search. Each type builds only
  what changed in its own folder: change type without `make clean`.
- The build does not need the TAP.

## Use sp.py, not hand edits

`sp.py` is `lib/gitinit2gameshit/tools/sp.py`. Run it from this directory.

- `sp.py bank add NAME NUMBER` makes a 16K bank and adds it to `banks.mk`.
  `sp.py bank add NAME PAGE --page` makes an 8K page instead.
- `sp.py bank list` shows main memory and the banks, with their files.
- `sp.py lib add FUNCTION BANK` adds a library function, and every library
  function it calls, to a list. `BANK` is a bank name, a bank number, a page
  name, or `main`. Read its warnings: they quote the doc rules about where the
  function may be linked.
- `sp.py core set VERSION` states the core version the project requires, for
  example 3.03.03. A framework folder that needs a newer core stops the build.
- `sp.py check` compiles every framework file.
- `sp.py size` lists the bytes that each bank and page uses and has free, after
  a build. With a bank or page name, or `main`, it lists what is in it.
- `sp.py trk compile SONG.spm --out FILE` compiles a song for the music player,
  the framework's `tracker` folder (`docs/tracker.md`).

Your own `.c` files go in the `.lst` of the bank, or of main memory, where they
belong. Code in a bank runs at 0xC000; call it from main memory with `sp_far16`
or `sp_far16_ptr`. Code in a page runs at 0xC000 too; call it with `sp_far8` or
`sp_far8_ptr` (see the framework's `docs/mem.md`).
