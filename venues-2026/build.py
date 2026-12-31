"""Build the 2026 venues carousel (1080x1350). Photos are cropped and resized only, never recolored."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
W, H, GAP = 1080, 1350, 8
RED, CREAM, BLACK = "#df2731", "#efe6d2", "#000000"

# key: (name, city, crop center x, center y, crop width as a fraction of the photo)
ROOMS = {
    "stand": ("The Stand", "New York", .62, .5, .675),
    "broadway": ("Broadway Comedy Club", "New York", .47, .5, .896),
    "nycc": ("New York Comedy Club", "New York", .33, .31, .5625),
    "rodneys": ("Rodney's", "New York", .32, .33, .6),
    "stmarks": ("St. Marks Comedy Club", "New York", .5, .47, 1),
    "buddha": ("The Buddha Room", "New York", .5, .36, 1),
    "silvana": ("Silvana", "New York", .5, .31, 1),
    "ottos": ("Otto's Shrunken Head", "New York", .42, .52, .85),
    "whiskey": ("The Whiskey Cellar", "New York", .36, .57, .72),
    "uprose": ("Uprose", "New York", .5, .38, 1),
    "skywise": ("SkyWise", "New York", .47, .53, .73),
    "local": ("The Local", "New York", .5, .62, 1),
    "eastville": ("EastVille Comedy Club", "New York", .5, .46, 1),
    "flop": ("Flop House", "New York", .5, .3, 1),
    "alligator": ("Alligator Lounge", "New York", .5, .45, 1),
    "easy": ("Easy Lover", "New York", .5, .48, 1),
    "tiny": ("The Tiny Cupboard", "New York", .56, .42, .8),
    "dacia": ("Dacia Gallery", "New York", .5, .73, 1),
    "salzy": ("Salzy", "New York", .5, .53, 1),
    "zofia": ("Zofia's Hideout", "New York", .67, .5, .65),
    "edison": ("Hotel Edison", "New York", .47, .42, .55),
    "gutter": ("The Gutter", "New York", .42, .45, .89),
    "marketbar": ("Market Bar and Brewery", "New York", .48, .58, .89),
    "greenpoint": ("Greenpoint Comedy Club", "New York", .48, .53, .85),
    "comedy13": ("Comedy Club 13", "Lausanne", .5, .55, .8),
    "flanagans": ("Flanagan's", "Geneva", .5, .6, .7),
    "catrin": ("El Catrín", "Geneva", .62, .68, .76),
    "diff": ("Diff Sociobar", "Lausanne", .5, .47, .8),
    "rooftop": ("Rooftop 105", "Geneva", .5, .57, 1),
    "porche": ("Le Porche", "Lausanne", .5, .53, 1),
    "note97": ("97 Notes", "Valletta, Malta", .5, .74, 1),
    "flavors": ("Flavors", "Malta", .5, .4, 1),
}
# Played in 2026 but no photo yet: these appear on the list slide only.
NAME_ONLY = {"secretpour": "Secret Pour", "petes": "Pete's Candy Store", "sleepwalk": "Sleepwalk"}
SLIDES = [
    ["stand"], ["broadway"], ["nycc", "rodneys"], ["stmarks"], ["buddha"], ["silvana", "tiny"], ["ottos", "greenpoint"],
    ["whiskey", "uprose"], ["skywise", "local"], ["eastville", "flop"], ["alligator", "easy"],
    ["dacia", "salzy"], ["zofia", "edison", "gutter", "marketbar"],
    ["comedy13"], ["flanagans", "catrin"], ["diff", "rooftop"], ["porche"], ["note97", "flavors"],
]


def font(name, size):
    return ImageFont.truetype(str(HERE / "fonts" / name), size)


def anton(size):
    return font("Anton-Regular.ttf", size)


def barlow(size):
    return font("BarlowCondensed-SemiBold.ttf", size)


# Wide tiles cut off heads in these, so the crop moves up.
TILE_Y = {"stand": .36, "silvana": .4, "edison": .34, "buddha": .33, "zofia": .44}


def crop(key, w, h):
    _, _, cx, cy, frac = ROOMS[key]
    img = Image.open(HERE / "src" / f"{key}.jpg").convert("RGB")
    if w > h * 1.05 and w < 600:
        cy = TILE_Y.get(key, cy)
    cw = img.width * frac
    ch = cw * h / w
    if ch > img.height:
        cw, ch = img.height * w / h, img.height
    x = min(max(cx * img.width - cw / 2, 0), img.width - cw)
    y = min(max(cy * img.height - ch / 2, 0), img.height - ch)
    return img.resize((w, h), Image.LANCZOS, box=(x, y, x + cw, y + ch))


def label(draw, key, x, bottom, size):
    """Solid black tag, so the photo under it stays untouched."""
    name, city = ROOMS[key][:2]
    big, small = anton(size), barlow(round(size * .62))
    pad = round(size * .32)
    width = max(draw.textlength(name.upper(), font=big), draw.textlength(city, font=small))
    top = bottom - round(size * 2.35)
    draw.rectangle((x, top, x + width + pad * 2 + 10, bottom), fill=BLACK)
    draw.rectangle((x, top, x + 9, bottom), fill=RED)
    draw.text((x + 10 + pad, top + size * 1.27), name.upper(), font=big, fill=CREAM, anchor="ls")
    draw.text((x + 10 + pad, bottom - size * .38), city, font=small, fill=CREAM, anchor="ls")


def photo_slide(keys):
    page = Image.new("RGB", (W, H), BLACK)
    draw = ImageDraw.Draw(page)
    half_h, half_w = (H - GAP) // 2, (W - GAP) // 2
    if len(keys) == 1:
        boxes, size = [(0, 0, W, H)], 66
    elif len(keys) == 2:
        boxes, size = [(0, i * (half_h + GAP), W, half_h) for i in range(2)], 52
    else:
        boxes = [(c * (half_w + GAP), r * (half_h + GAP), half_w, half_h) for r in range(2) for c in range(2)]
        size = 38
    for key, (x, y, w, h) in zip(keys, boxes):
        page.paste(crop(key, w, h), (x, y))
        label(draw, key, x, y + h - (48 if len(keys) == 1 else 0), size)
    return page


def logo(page, width, xy):
    mark = Image.open(HERE.parent / "wrapped-2026" / "logo_white.png").convert("RGBA")
    mark = mark.resize((width, round(mark.height * width / mark.width)), Image.LANCZOS)
    page.paste(mark, xy, mark)


def mosaic(page, keys, boxes_w, y0, tile_h, rows, g=5):
    """Fill `rows` rows edge to edge; rows may differ by one tile when the count is uneven."""
    base, extra = divmod(len(keys), rows)
    i = 0
    for r in range(rows):
        n = base + (r < extra)
        for c in range(n):
            x0, x1 = round(c * (boxes_w + g) / n), round((c + 1) * (boxes_w + g) / n) - g
            page.paste(crop(keys[i], x1 - x0, tile_h), (x0, y0 + r * (tile_h + g)))
            i += 1


def cover():
    page = Image.new("RGB", (W, H), BLACK)
    keys, half = list(ROOMS), -(-len(ROOMS) // 2)
    tile_h, g = 176, 5
    band_top, band_h = 3 * (tile_h + g), H - 6 * (tile_h + g) + g
    mosaic(page, keys[:half], W, 0, tile_h, 3)
    mosaic(page, keys[half:], W, band_top + band_h, tile_h, 3)
    draw = ImageDraw.Draw(page)
    draw.text((40, band_top + 128), "EVERY PLACE I DID", font=anton(100), fill=CREAM, anchor="ls")
    draw.text((40, band_top + 243), "STAND-UP IN 2026", font=anton(100), fill=RED, anchor="ls")
    logo(page, 170, (W - 210, band_top + 14))
    draw.text((W - 40, band_top + 243), "@ARTEMISFUNNY", font=barlow(38), fill=CREAM, anchor="rs")
    return page


def poster():
    """One 4:5 picture for X: every room labeled, 2160x2700 so names stay readable."""
    pw, ph, band, g = 2160, 2700, 300, 8
    page = Image.new("RGB", (pw, ph), BLACK)
    draw = ImageDraw.Draw(page)
    draw.text((60, 215), "EVERY PLACE I DID", font=anton(150), fill=CREAM, anchor="ls")
    x = 60 + draw.textlength("EVERY PLACE I DID ", font=anton(150))
    draw.text((x, 215), "STAND-UP IN 2026", font=anton(150), fill=RED, anchor="ls")
    keys, cols = list(ROOMS), 5
    rows = -(-(len(keys) + bool(NAME_ONLY)) // cols)
    th = (ph - band - g * (rows - 1)) // rows
    tw = (pw - g * (cols - 1)) // cols
    for i, key in enumerate(keys):
        r, c = divmod(i, cols)
        x, y = c * (tw + g), band + r * (th + g)
        page.paste(crop(key, tw, th), (x, y))
        size = 40
        while draw.textlength(ROOMS[key][0].upper(), font=anton(size)) > tw - 50:
            size -= 1
        label(draw, key, x, y + th, size)
    i = len(keys)
    r, c = divmod(i, cols)
    x, y = c * (tw + g) + 30, band + r * (th + g)
    if NAME_ONLY:
        draw.text((x, y + 70), "ALSO", font=anton(52), fill=RED, anchor="ls")
        for n, name in enumerate(NAME_ONLY.values()):
            draw.text((x, y + 130 + n * 54), name, font=barlow(46), fill=CREAM, anchor="ls")
    if i % cols:
        mark_x = pw - tw if (cols - i % cols) > 1 or not NAME_ONLY else x
        logo(page, 210, (mark_x + 210, y + 90))
        total = len(ROOMS) + len(NAME_ONLY)
        draw.text((x + 480, y + 160), f"{total} ROOMS", font=anton(104), fill=CREAM, anchor="ls")
        draw.text((x + 480, y + 280), "3 COUNTRIES", font=anton(104), fill=RED, anchor="ls")
    return page


def list_slide():
    page = Image.new("RGB", (W, H), BLACK)
    draw = ImageDraw.Draw(page)
    groups = [("New York", [k for k in ROOMS if ROOMS[k][1] == "New York"]),
              ("Switzerland", [k for k in ROOMS if ROOMS[k][1] in ("Geneva", "Lausanne")]),
              ("Malta", [k for k in ROOMS if "Malta" in ROOMS[k][1]])]
    names = {k: v[0] for k, v in ROOMS.items()} | NAME_ONLY
    groups[0][1].extend(NAME_ONLY)
    draw.text((60, 150), "THE WHOLE LIST", font=anton(92), fill=CREAM, anchor="ls")
    logo(page, 170, (W - 230, 34))
    y = 250
    for title, keys in groups:
        draw.text((60, y), title.upper(), font=anton(46), fill=RED, anchor="ls")
        y += 54
        rows = -(-len(keys) // 2)
        for i, key in enumerate(keys):
            c, r = divmod(i, rows)
            draw.text((60 + c * 500, y + r * 45), names[key], font=barlow(41), fill=CREAM, anchor="ls")
        y += rows * 45 + 40
    draw.text((W - 60, H - 50), "@ARTEMISFUNNY", font=barlow(42), fill=CREAM, anchor="rs")
    return page


def main():
    assert sorted(k for s in SLIDES for k in s) == sorted(ROOMS), "every room needs exactly one photo"
    pages = [cover()] + [photo_slide(s) for s in SLIDES] + [list_slide()]
    assert len(pages) <= 20, "Instagram allows 20 slides"
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for i, page in enumerate(pages, 1):
        page.save(out / f"venues_2026_{i:02d}.jpg", quality=95, subsampling=0)
    poster().save(out / "venues_2026_x.jpg", quality=93, subsampling=0)
    pages[0].save(out / "venues_2026_linkedin.pdf", save_all=True, append_images=pages[1:], resolution=150, quality=93)
    sheet = Image.new("RGB", (5 * 400, 4 * 500), "#444444")
    for i, page in enumerate(pages):
        sheet.paste(page.resize((392, 490), Image.LANCZOS), (i % 5 * 400 + 4, i // 5 * 500 + 5))
    sheet.save(out / "contact_sheet.jpg", quality=92)
    print(len(pages), "slides,", len(ROOMS) + len(NAME_ONLY), "rooms")


if __name__ == "__main__":
    main()
