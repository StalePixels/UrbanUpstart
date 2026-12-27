# Urban Upstart Enhancer

A mod of the Spectrum adventure Urban Upstart for the ZX Spectrum Next, with new 256-colour pictures of the locations. Its start-up is that of [SPO/OGE](https://github.com/StalePixels/SPOOGE).

<img src="docs/screenshots/loading.png" width="256" height="192" alt="The loading screen"> <img src="docs/screenshots/bookshop.png" width="256" height="192" alt="Grime Street, opposite Arthur's Books"> <img src="docs/screenshots/kitchen.png" width="256" height="192" alt="The kitchen">

## Get the game

The game is on SPUN, the Next's package manager: [Urban Upstart Enhancer](https://spun.nextbestnetwork.com/catalogue/f81s1u). On a Next with SPUN:

```
.spun get f81s1u
```

Or download the [zip](https://spun.nextbestnetwork.com/catalogue/f81s1u/download), copy its files to a folder on the SD card, and open `UrbanUpstart.nex` in the NextZXOS Browser. The game's page is [www.stalepixels.com/dev/spooge/urban_upstart](https://www.stalepixels.com/dev/spooge/urban_upstart/).

The first run downloads the original tape file through the Next's WiFi and saves it as `URBANUPS.TAP`, beside the NEX. Later runs need no network. You can also put the file there yourself. The program checks its size and its CRC32 at each start, and never writes over a file that is on the card.

## Keys

Type a command and press ENTER.

| Key | What it does |
|---|---|
| left, right | move in the line |
| up, down | go through the commands that you typed before |
| DELETE | deletes a character |
| GRAPH (CAPS SHIFT + 9) | changes between the new and the original pictures |

SAVE and LOAD use the file `URBANUPS.SAV`, beside the NEX. There is one saved game.

## Build

You need Docker, with the image `z88dk/z88dk:latest`, git and Python 3.9 or later. After a clone, get the framework:

```
git submodule update --init
```

`make` builds `build/debug/UrbanUpstart.nex` and `make release` builds `build/release/UrbanUpstart.nex`. `make -j4` is faster. The build does not need the original tape file.

## Licence

The framework in the program, Git Init to Games Hit, is Copyright (c) 2026 Xalior/Stale Pixels, under the [MIT licence](https://github.com/StalePixels/gitinit2gameshit/blob/main/LICENSE).
