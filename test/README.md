# Tests

The tests need the original at `original/URBANUPS.TAP`. They run the program and the original in the emulator with pinesy-harness, and read memory. Results are in `build/test/`.

Set these variables. A test stops and names the one that is missing.

| Variable | What it is |
|---|---|
| `PINESY_HARNESS` | the folder of pinesy-harness |
| `PINESY_HARNESS_IMAGES` | a folder for the clones of the SD card |
| `PINESY` | the Pinesy binary, for the original in `play.py` and `pictures.py` |
| `UU_ROM` | the ROM of the 48K Spectrum, for the same two |

## The rules against the original

```
make
test/play.py win crime
BUILD_TYPE=release test/play.py win
```

`play.py` types the commands of a list in `test/lists/` into the original (`original.lua`, a 48K Spectrum) and into our program (`ours.lua`). At each command these must be equal: the text rows, every line that scrolled up, the flags, the record of the location and the random seed.

| List | What it plays |
|---|---|
| `win` | the whole game, to the end that wins |
| `crash` | the flight that loses, and the limit of carried objects |
| `hazards` | cats, scarf, fan, rats, rain and mud |
| `crime` | each charge that the police can make, the hospital and the cell |
| `things` | objects, doors, keys, giving, dialling, the bank, and empty commands |
| `tour1`, `tour2` | the description of every location |
| `odd`, `side` | the faults of the original at the doors and with KILL |
| `random1` to `random8` | random commands from `random_list.py` |

The original has a tape and our program has a file for SAVE and LOAD, so no list has them. `keys` below tests them.

## The rest of the program

```
make
test/run.py
test/run.py keys
```

| Job | What it checks |
|---|---|
| `keys` | the title text, editing, history, GRAPH, SAVE and LOAD |
| `first` | the download from the real server, then a start with no WiFi module |

The errors of the start-up are in the tests of SPO/OGE.

## The release, as a player gets it

```
make release
test/pictures.py
```

`pictures.py` puts only the NEX in a folder on a card, with no TAP. The NextZXOS browser starts it. The first start downloads the TAP. Later starts, on copies of that card, play `win` with GRAPH pressed on the way, and show every location. At each command Layer 2, through its palette, must be the PNG in `art/`. It needs PIL.

## The state block

`uu` in `src/uu.h` starts with the marker `UUSTATE`, which the program makes at start-up. `ours.lua`, `keys.lua` and the scenarios use offsets from the marker. A change to `uu_state_t` before `room` moves them.
