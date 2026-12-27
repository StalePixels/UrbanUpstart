# Urban Upstart Enhancer

A mod of the Spectrum adventure Urban Upstart for the ZX Spectrum Next, with new 256-colour pictures of the locations. Its start-up is that of SPO/OGE.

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
