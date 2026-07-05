# Integrating Nekogotchi into the Pala Note firmware

These are the edits to make in **your own copy** of the Pala Note firmware. This repo
ships the new files and the change instructions only — it does not include any of the
base firmware.

Firmware layout assumed: an Arduino sketch `pala_note/` with `pala_note.ino`,
`config.h`, `types.h`, and modules under `src/app/`.

---

## 1. Drop in the new files

Copy from this repo into the sketch:

```
pet/pet.h            ->  src/app/pet.h
pet/pet.cpp          ->  src/app/pet.cpp
cat_sprites/*.h      ->  src/app/cat_sprites/
```

`pet.cpp` expects to sit in `src/app/` — its includes are relative to that location
(`../../config.h`, `draw.h`, `cat_sprites/cat_sprites.h`, etc.).

---

## 2. `config.h` — add the tunable constants

Append before the closing `#endif`:

```c
/* ── Nekogotchi (virtual pet) ─────────────────────────────────────────────── */
#define PET_FILE               "/pet.dat"
#define PET_START_HUNGER       85
#define PET_START_HAPPY        85
#define PET_START_ENERGY       90
#define PET_DECAY_HUNGER_PH    3
#define PET_DECAY_HAPPY_PH     2
#define PET_RECOVER_ENERGY_PH  8
#define PET_FEED_HUNGER        50
#define PET_PLAY_HAPPY         20
#define PET_PLAY_ENERGY        15
#define PET_PET_HAPPY          10
#define PET_ELAPSED_CAP_H      48
#define PET_ACTION_MS          1400
#define PET_TH_HUNGRY          30
#define PET_TH_SLEEP_ENERGY    20
#define PET_TH_SAD             15
#define PET_TH_HAPPY           70
#define PET_SPRITE_X           25
#define PET_SPRITE_Y           26
#define PET_BAR_Y              178
```

---

## 3. `types.h` — new state + bigger menu

Add `STATE_CAT` to the `AppState` enum (e.g. before `STATE_ERROR`), and bump the menu
count:

```c
// in enum AppState { ... , STATE_TRANSFER,
  STATE_CAT,
// STATE_ERROR };

#define MENU_COUNT  5   // was 4
```

---

## 4. `pala_note.ino` — wire it up

**Include** (with the other `src/app` includes):

```c
#include "src/app/pet.h"
```

**Menu items** — add `"Cat"`:

```c
const char* MENU_ITEMS[] = { "Notes", "Tags", "Sync", "Settings", "Cat" };
```

**Menu select handler** — make the Settings branch explicit and add Cat as the new
last entry (index 4):

```c
} else if (menuCursor == 3) {
  settingsCursor = 0;
  state = STATE_SETTINGS;
  showSettings(settingsCursor);
} else {                 // index 4 = Cat
  state = STATE_CAT;
  petEnter();
}
```

**Main loop dispatch** — add a branch in the state `if/else` chain:

```c
else if (state == STATE_CAT) {
  petLoop();
}
```

**Battery-warning redraw** (optional but tidy) — in the switch that redraws after a
battery warning, add:

```c
case STATE_CAT: petRedraw(); break;
```

---

## 5. `ui.cpp` — make the menu fit 5 items

The stock `showMenu` is spaced for 4 items and would clip the 5th. Adjust the layout
constants so 5 tiles fit within the 200 px height:

```c
// was: const int y0 = 42, step = 36;  tiles 168x31
const int y0 = 38, step = 32, tileH = 28;
// use tileH for the tile height and drawStrInBox height
```

---

## 6. Build settings

The sprites add ~23 KB and push the sketch past the default 1.25 MB app partition.
In the Arduino IDE choose a larger app partition, e.g.
**Tools → Partition Scheme → “Huge APP (3MB No OTA/1MB SPIFFS)”**. This is safe: the
project uses no OTA and no internal flash filesystem (all data lives on the SD card).

Symptom if you skip this: *“Sketch too big / text section exceeds available space.”*

---

## APIs used from the base firmware

`pet.cpp` relies on these existing symbols (verify the names match your firmware
version):

- Drawing: `drawBitmap1BPP`, `clearWhite`, `refresh`, `drawStr`, `drawStrC`,
  `strokeRoundRect`, `fillRoundRect`, `hline`, `textW`, `uiFontHeight`, `W`
- UI: `drawModernPill`, `showMenu`
- Buttons: `readButtonEvent`, `BTN_REC`, `BTN_PWR`, `EV_SINGLE/LONG/DOUBLE`
- Time: `rtcReadUtcTm`, `utcTmToEpoch`
- Sounds: `soundNext`, `soundSelect`, `soundBack`, `soundSaved`, `soundSuccess`
- Globals: `state`, `menuCursor`
