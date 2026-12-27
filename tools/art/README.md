# The Enhanced pictures

`make.py` draws one picture for each location into `art/enhanced/NNN.png`: 256 x 72, 8-bit palette, each with its own palette, index 227 unused. `loading.py` makes `art/loading/screen.png`. Both need PIL and numpy.

    python3 make.py              all of them
    python3 make.py 13 43        two of them
    python3 loading.py           the loading screen; it reads original/URBANUPS.TAP
    python3 check.py FILE ...    size, palette, stray pixels, checkerboards

`art/loading/screen.png` holds shapes of the original screen, so it does not go into git. `loading.py` holds nothing of the original.

## The rule for colour

Colours come first. `palette.py` lists them: named ramps of eight Next colours, 3 bits for each channel, from dark to light. Everything is drawn directly in those colours, one whole pixel at a time.

- A surface is one flat colour. Light and shade move it a whole number of steps along its ramp, with a clear edge between the steps.
- Texture is drawn on purpose: brick courses, stone joints, slats, cracks, blades of grass.
- Letters are solid, in one or two colours.
- There is no dither, no noise, no blur, no soft edge, and no conversion from other colours.

`check.py` counts single stray pixels and checkerboards. What it finds in a good picture is deliberate: diagonal strokes of letters, eyes, wire mesh, rain, dial marks. A flat surface has none.

## Files

- `palette.py`: the ramps, and the names for colours (`"brick"`, `"brick-1"`, `"@763"`).
- `pix.py`: the drawing engine. A scene is a set of shapes in metres; each pixel takes the shape at its centre. `Face` holds the marks on a surface. `Pixels` is for work by hand on the finished picture.
- `sky.py`: the sky in flat bands, clouds, hills and far roofs.
- `town.py`: buildings, streets, vehicles, fences and street furniture. `rooms.py`: rooms and furniture. `plants.py`: trees, bushes and grass. `people.py`: the three people.
- `letters.py`: two alphabets for signs.
- `scenes_*.py`: the pictures. `places.py`: the list of them.

## The town

Numbers go west by one and north by ten. Location 3 is the south end of Grime Street, 93 is its north end.

```
 N  100  99  98  97  96  95  94  93  92  91
     90  89  88  87  86  85  84  83  82  81
     80  79  78  77  76  75  74  73  72
     70  69  68  67  66  65  64  63      61
     60  59      57  56  55  54  53  52  51
     50  49  48  47  46  45  44  43  42
     40  39  38  37  36  35  34  33  32  31
     30  29  28  27  26  25  24  23  22  21
     20  19  18  17  16  15  14  13  12  11
 W   10   9   8   7   6   5   4   3   2   1   E
```

Scarthorpe is a worn-out mill town in the north of England, about 1983: red brick terraces, slate roofs, stone lintels, concrete lamps with orange light, mill chimneys and cooling towers behind.

### Light

It is a summer evening. The sun is low in the north-west (`SUN_YAW`, `SUN_EL` in `sky.py`) in every outdoor picture.

- A view to the west looks into the light: yellow sky, brown far roofs, the sun itself.
- A view to the north has a pale sky with a yellow foot and grey hills.
- A view to the east or south has the light behind it: blue sky, violet or green hills, warm walls.
- The church and the graveyard (25, 26) look into the dark end of the sky: violet dusk, moon and stars.
- Locations 65 and 75 have the rain. The building site (57, 66, 67, 68) is under the edge of the cloud: grey light, no hard shadows.

### Ramps for each district

| Places | Ramps |
|---|---|
| Grime Street, Amputation Road, Muck Alley | `brick`, `dbrick`, `stone`, `slate`, `tar`, `path` |
| Back of our house | `obrick` |
| Our house | hall `blue`, landing `sky`, kitchen `yellow`, red room `red`, living room `red-1`, store `mint-1` |
| Park | `grass`, `leaf` with the light behind us, `goldleaf` against the light, `pine` |
| Leafy Lane, football ground, wasteland, end of the road | `dry`, `bark` |
| Church and graveyard | `slate`, `pine` |
| Hospital | `white`, `steel`, with a `sky` line on the floor; the lower wall has its own ramp in each place |
| Bank, Town Hall | `stone`, `navy`; `sand`, with `pink` inside |
| Yellow wall | `ybrick` |
| Building site | `mud`, `concrete`, `orange` |
| Airport and fence | `grass`, `steel`, `concrete`, `blue`, `white` |
| Police | `navy`, `cream`; the cell `slate` |
| Cellar and old house | `stone-1`, `dbrick`, `violet`, `rust` |

### What stays the same

- Grime Street (3, 13, 23, 33, 43, 53, 63, 73, 83, 93) is one model, `grime()` in `scenes_grime.py`: terraces to the south, the bookshop on the west side opposite our front door, the alley, the bank, a lawn on the corner, the crossroads, warehouses and the phone box, then open land.
- Our house has a blue front door with a fan light. It is the same door from inside (22). The kitchen is to the south of the hall and the living room to the north; the red room is seen through its door from the landing (21).
- Street names are black letters on a white plate.
- The hospital outside (49) has three floors of glass and green panels. Inside, every place has white upper walls, tubes of light and a blue line on the floor. The finish of the lower wall (paint, tiles, brick, boards) belongs to one place only. Windows, curtains, radiators and pipes are all that hangs on the walls. The exits set the shape of each place.
- The tall fence is chain link on concrete posts with cranked tops and two strands of barbed wire. A diamond of the mesh is always about 17 pixels wide, so that it stays a set of clear lines and never looks like dither. It always faces the viewer: a slanted mesh would close up into a pattern.
- The old house (`old_house()`) is the same in 86 and 96. The bridge is in 85 and 86.
- The chimneys, cooling towers and hills on the skyline have fixed compass headings, so two views in the same direction agree.

### People

- Football fan (36): cropped hair, red shirt, denim jacket, rolled jeans, big red boots, hands on hips.
- Airport officer (89): peaked cap, brown moustache, dark blue uniform with gold bars, one hand held out, behind a desk.
- Police sergeant (81): heavy build, grey moustache, cap with a chequered band, tunic with silver buttons and three stripes, behind the counter.

The words on signs are only words of the original: from its texts, or from its own pictures. A place without such words has no written sign, and no empty one.

## The original's drawings

These pictures replace the original's drawings, so everything that a drawing shows is in the picture of its location, and on the same side: signs, people, vehicles, buildings, doors, paths, trees, the sun. Compare with the original before you change one.

## Nothing that is not in the game

A thing that a player could take for part of the game (an object, a person, a vehicle, an animal, a door, a sign) is in a picture only if the location's text or the original's drawing has it. A door is drawn only where the player can go, or on the front of a house in a street. What a place must have to be recognised stays: a sink in the kitchen, a curtain in a ward, scaffold on a building site. The rest is land, sky, trees and buildings.

Things that the player can take are never in a picture, because the player can move them.
