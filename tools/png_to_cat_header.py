#!/usr/bin/env python3
"""
png_to_cat_header.py — turns the source cat PNGs into device-ready 1-bit headers.

Output format matches a standard 1bpp GFX bitmap: row-major, MSB-first, 1 = black,
stored PROGMEM. It is drawn on the device via drawBitmap1BPP()
(rb = (w+7)/8, bit = bits[y*rb + x/8] >> (7-x%8)).

Per image:
  1. Auto-detect a decorative frame (framed -> crop it away, frameless -> untouched)
  2. Crop to the motif's bounding box
  3. Pad to a square with a uniform margin (equal apparent size across poses)
  4. LANCZOS downscale to TARGET, threshold at 128 -> 1-bit
  5. Pack the bits and write a C header

Run:  python3 tools/png_to_cat_header.py     (needs Pillow + numpy)
"""
from PIL import Image, ImageOps
import numpy as np
import os

HERE   = os.path.dirname(os.path.abspath(__file__))
REPO   = os.path.dirname(HERE)                 # repo root
SRC    = os.path.join(REPO, "art")             # source PNGs
OUTDIR = os.path.join(REPO, "cat_sprites")     # generated headers
TARGET = 150
MARGIN = 1.15    # 15 % margin around the motif

# source file -> target sprite name (5 moods + 3 actions = MVP set)
MAPPING = [
    ("normal.png",   "cat_content"),
    ("happy.png",    "cat_happy"),
    ("hungrig.png",  "cat_hungry"),
    ("muede.png",    "cat_sleep"),
    ("traurig.png",  "cat_sad"),
    ("cat_eat1.png", "cat_eat"),
    ("cat_play.png", "cat_play"),
    ("cat_purr.png", "cat_purr"),
]


def detect_frame(gray):
    a = np.asarray(gray) < 128
    h, w = a.shape
    b = max(2, int(h * 0.03))
    ring = np.concatenate([a[:b, :].ravel(), a[-b:, :].ravel(),
                           a[:, :b].ravel(), a[:, -b:].ravel()])
    return ring.mean() > 0.15


def to_onebit(path):
    im = Image.open(path).convert("L")
    if detect_frame(im):
        w, h = im.size
        ins = int(w * 0.09)
        im = im.crop((ins, ins, w - ins, h - ins))
    inv = ImageOps.invert(im.point(lambda p: 0 if p < 128 else 255))
    bbox = inv.getbbox()
    if bbox:
        im = im.crop(bbox)
    cw, ch = im.size
    side = int(max(cw, ch) * MARGIN)
    canvas = Image.new("L", (side, side), 255)
    canvas.paste(im, ((side - cw) // 2, (side - ch) // 2))
    small = canvas.resize((TARGET, TARGET), Image.LANCZOS)
    return small.point(lambda p: 255 if p >= 128 else 0).convert("1")


def pack_1bpp(img):
    w, h = img.size
    a = np.asarray(img, dtype=np.uint8)
    black = (a == 0).astype(np.uint8)
    rb = (w + 7) // 8
    out = bytearray(rb * h)
    for y in range(h):
        for x in range(w):
            if black[y, x]:
                out[y * rb + (x >> 3)] |= (1 << (7 - (x & 7)))
    return bytes(out), rb


def emit_header(name, data, rb, w, h):
    up = name.upper()
    lines = [
        "#pragma once",
        "#include <Arduino.h>",
        "",
        f"// {name}: 1bpp, row-major, MSB-first (1 = black). Generated from PNG.",
        f"#define {up}_WIDTH  {w}",
        f"#define {up}_HEIGHT {h}",
        "",
        f"const uint8_t {name}[] PROGMEM = {{",
    ]
    for y in range(h):
        row = data[y * rb:(y + 1) * rb]
        lines.append("  " + ", ".join(f"0x{b:02x}" for b in row) + ",")
    lines.append("};")
    with open(os.path.join(OUTDIR, name + ".h"), "w") as f:
        f.write("\n".join(lines) + "\n")


def emit_index(names, w, h):
    lines = ["#pragma once",
             "// Aggregate header for all cat sprites (MVP).",
             f"#define CAT_W {w}", f"#define CAT_H {h}", ""]
    lines += [f'#include "{n}.h"' for n in names]
    with open(os.path.join(OUTDIR, "cat_sprites.h"), "w") as f:
        f.write("\n".join(lines) + "\n")


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    names = []
    for src, name in MAPPING:
        p = os.path.join(SRC, src)
        if not os.path.exists(p):
            print(f"  MISSING: {src}  (skipped)")
            continue
        img = to_onebit(p)
        data, rb = pack_1bpp(img)
        emit_header(name, data, rb, TARGET, TARGET)
        names.append(name)
        blk = sum(bin(b).count("1") for b in data)
        print(f"  {src:14s} -> {name}.h  ({len(data)} B, black {100*blk/(TARGET*TARGET):.1f}%)")
    emit_index(names, TARGET, TARGET)
    print(f"  cat_sprites.h  ({len(names)} sprites)")
    print(f"Output: {OUTDIR}")


if __name__ == "__main__":
    main()
