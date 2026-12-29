"""Nude Passport Photo carousel: slide 1 is the usual two-photo slide, slide 2 is the punch on one full photo.

Usage: python3 nude_passport_photo.py [photos_dir] [out_dir]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

from split_posts import FONT, GAP, H, PANEL_H, W, caption

PHOTOS = "/mnt/project-files/photos/stills-bank/comedy13-2026-12-08"
HANDLE = "@artemisfunny"
SETUP = "You can submit digital passport photos now, so my friend accidentally sent them a nood."  # algospeak for Instagram only
TURN = "Can you imagine if that slips through? Next time she's trying to fly:"
PUNCH = "\u201cMiss, please take off your top. We need to confirm your identitty.\u201d"  # spelling is Artem's

# Crops in photo pixels (left, top, right, bottom). The halves share one crop, so only his face changes.
HALF = (270, 800, 270 + 620, 800 + round(620 * PANEL_H / W))
FULL = (300, 770, 300 + 560, 770 + 700)


def crop(photos, name, box, size):
    im = ImageOps.exif_transpose(Image.open(os.path.join(photos, name))).convert("RGB")
    return im.crop(box).resize(size, Image.LANCZOS)


def handle(img):
    ImageDraw.Draw(img).text((W - 36, H - 26), HANDLE, font=ImageFont.truetype(FONT, 30), fill="white",
                             anchor="rs", stroke_width=2, stroke_fill=(20, 20, 20))


def main():
    photos = sys.argv[1] if len(sys.argv) > 1 else PHOTOS
    out = sys.argv[2] if len(sys.argv) > 2 else "out"
    os.makedirs(out, exist_ok=True)

    one = Image.new("RGB", (W, H), "white")
    one.paste(crop(photos, "neutral/c13_1208_214.17.png", HALF, (W, PANEL_H)), (0, 0))
    one.paste(crop(photos, "neutral/c13_1208_230.00.png", HALF, (W, PANEL_H)), (0, PANEL_H + GAP))
    caption(one, SETUP, 44, PANEL_H - 36)
    caption(one, TURN, 48, H - 76)
    handle(one)
    one.save(os.path.join(out, "split_nude_passport_photo_1.jpg"), quality=92)

    two = crop(photos, "smile/c13_1208_680.67.png", FULL, (W, H))
    caption(two, PUNCH, 60, H - 90)
    handle(two)
    two.save(os.path.join(out, "split_nude_passport_photo_2.jpg"), quality=92)


if __name__ == "__main__":
    main()
