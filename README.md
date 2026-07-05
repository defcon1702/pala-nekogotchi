# Nekogotchi 🐱

A tiny, fully **offline** Tamagotchi-style virtual cat for the **Pala Note** — a
palm-sized ESP32-S3 voice-note device with a 200×200 e-paper display. Feed it, play
with it, pet it. The cat ages in real time even while the device deep-sleeps, because
its state is advanced from the on-board RTC clock.

This repository contains **only my own additions** — the feature module, the sprite
set, the conversion pipeline, and the design docs. It is a drop-in add-on, **not** a
fork of the Pala Note firmware.

> **Credit:** The Pala Note device and its base firmware are **© Paul Lagier**
> ([paullagier.craft.me](https://paullagier.craft.me)), sold for personal use. This
> add-on is built on top of that firmware but does **not** redistribute any of it —
> see [`INTEGRATION.md`](INTEGRATION.md) for how to wire it into your own copy.

![Screens](art/_preview/screens_layout.png)

---

## What it does

- A cute 1-bit pixel-art cat with 5 moods and 3 action poses.
- Three stats (`hunger`, `happiness`, `energy`, 0–100) that decay/recover over
  **real** wall-clock time (read from the PCF85063 RTC), so the pet keeps “living”
  across deep-sleep.
- **No death** — the worst state is “very sad”, always recoverable.
- Runs entirely on-device: no Wi-Fi, no cloud, no companion app.
- Two-button control matching the device’s existing convention.

### Controls

Reached from the main menu (“Cat”). Bottom action bar `[Feed] [Play] [Pet] [Stats]`:

| Input                | Action                                        |
|----------------------|------------------------------------------------|
| **PWR (single)**     | move the action selector                       |
| **REC (single)**     | run the selected action (pose shows ~1.4 s)    |
| **REC (long/double)**| back to the menu                               |

### Stats & aging model

| Stat      | up                          | down / change            |
|-----------|-----------------------------|---------------------------|
| `hunger`  | Feed (+50)                  | time (−3/h)              |
| `happy`   | Play (+20), Pet (+10)       | time (−2/h)              |
| `energy`  | time / rest (+8/h)          | Play (−15)               |

Elapsed real time is applied once on entering the screen, capped at 48 h. State is
persisted to `/pet.dat` on the SD card as one line:
`v1,<born>,<lastSeen>,<hunger>,<happy>,<energy>`. All numbers are tunable — see the
constants block in [`INTEGRATION.md`](INTEGRATION.md).

Mood → sprite priority: `sleep` (energy<20) → `sad` (happy & hunger <15) →
`hungry` (<30) → `happy` (both >70) → `content`.

---

## Repository layout

```
pet/                 the feature module (drop into firmware src/app/)
  pet.h  pet.cpp
cat_sprites/          generated 1-bit sprite headers (8 poses + index)
tools/
  png_to_cat_header.py   PNG → C-header conversion pipeline
art/                  source pixel-art PNGs + rendered previews
docs/
  cat_feature_requirements.md   behaviour, data model, controls, structure
  cat_sprite_requirements.md    graphics spec (brief for an image AI)
INTEGRATION.md        exact edits to add this to the base firmware
```

---

## Sprites

8 × 1-bit, 150×150, drawn via the firmware’s `drawBitmap1BPP` (row-major, MSB-first,
1 = black). Total flash footprint ≈ 23 KB.

![All sprites](art/_preview/all_sprites_150px.png)

To regenerate the headers from the source art:

```bash
python3 tools/png_to_cat_header.py     # needs Pillow + numpy
```

The pipeline auto-detects and strips decorative frames, normalises size/position,
downscales (LANCZOS) and thresholds to 1-bit. Source→name mapping lives in the
script’s `MAPPING`.

---

## Installing into a Pala Note

You need your own copy of the Pala Note firmware. Then follow
[`INTEGRATION.md`](INTEGRATION.md): copy `pet/` and `cat_sprites/` into
`src/app/`, and apply the handful of edits to `config.h`, `types.h`, `ui.cpp` and
`pala_note.ino`. Build with a **large app partition** (e.g. “Huge APP (3MB No OTA)”)
— the sprites push the sketch past the default 1.25 MB partition.

---

## Status

Stage 1 (MVP) implemented. **Not yet flashed/verified on hardware.** Possible
Stage 2: night mode (RTC hours), shiver on cold (SHTC3 sensor), age stages, custom
sounds, 2-frame action animations.

## License

My own code and assets in this repo are released under the **MIT License**
(see [`LICENSE`](LICENSE)). This does **not** cover the Pala Note base firmware,
case files, or build guide, which remain © Paul Lagier.
