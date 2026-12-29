"""Shariagirlfriend carousel: slide 1 is the usual two-photo slide, slide 2 is the punch on one full photo.

Usage: python3 shariayourgirlfriend.py [photos_dir] [out_dir]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from split_posts import FONT, GAP, H, PANEL_H, W, caption

BANK = "/mnt/project-files/photos/stills-bank/guyznite-2026-01-15"
HANDLE = "@artemisfunny"
SETUP = "Mamdani has a new rent control program in Brooklyn."
TURN = "To qualify, you have to be polyamorous."
PUNCH = "Shariagirlfriend\nlaw."  # the pun stays one word (shortened by Artem, 2026-12-29)

HALF_WIDTH = 2000
# Crops in still pixels. Slide 1's x offsets put the neon sign in the same spot on both halves.
TOP = ("neutral/gz_247_0.jpg", 21)
BOTTOM = ("smile/gz_244_5.jpg", 67)
FULL = ("portrait/gz_354_5_full.jpg", (975, 0, 2375, 1750))  # full 4K frame, so sign and crowd both fit


def half(path, left):
    """One 1080-wide half starting `left` pixels into the still; the spare height comes off the bottom."""
    im = Image.open(path).convert("RGB")
    height = round(HALF_WIDTH * PANEL_H / W)
    return im.crop((left, 0, left + HALF_WIDTH, height)).resize((W, PANEL_H), Image.LANCZOS)


def handle(img):
    ImageDraw.Draw(img).text((W - 36, H - 26), HANDLE, font=ImageFont.truetype(FONT, 30), fill="white",
                             anchor="rs", stroke_width=2, stroke_fill=(20, 20, 20))


def main():
    photos = sys.argv[1] if len(sys.argv) > 1 else BANK
    out = sys.argv[2] if len(sys.argv) > 2 else "out"
    os.makedirs(out, exist_ok=True)

    one = Image.new("RGB", (W, H), "white")
    one.paste(half(os.path.join(photos, TOP[0]), TOP[1]), (0, 0))
    one.paste(half(os.path.join(photos, BOTTOM[0]), BOTTOM[1]), (0, PANEL_H + GAP))
    caption(one, SETUP, 50, PANEL_H - 44)
    caption(one, TURN, 50, H - 76)
    handle(one)
    one.save(os.path.join(out, "split_shariayourgirlfriend_1.jpg"), quality=92)

    two = Image.open(os.path.join(photos, FULL[0])).convert("RGB").crop(FULL[1]).resize((W, H), Image.LANCZOS)
    caption(two, PUNCH, 86, H - 110)
    handle(two)
    two.save(os.path.join(out, "split_shariayourgirlfriend_2.jpg"), quality=92)


if __name__ == "__main__":
    main()
