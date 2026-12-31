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
    "silvana": ("Silvana", "New York", .5, .5, 1),
    "ottos": ("Otto's Shrunken Head", "New York", .42, .52, .85),
    "whiskey": ("The Whiskey Cellar", "New York", .36, .57, .72),
    "uprose": ("Uprose", "New York", .5, .38, 1),
    "skywise": ("SkyWise", "New York", .47, .53, .73),
    "local": ("The Local", "New York", .5, .62, 1),
    "eastville": ("EastVille Comedy Club", "New York", .5, .46, 1),
    "flop": ("Flop House", "New York", .5, .3, 1),
    "metro": ("Metropolitan", "New York", .5, .45, 1),
    "easy": ("Easy Lover", "New York", .5, .48, 1),
    "laughpack": ("LaughPack Show", "New York", .5, .73, 1),
    "salzy": ("Salzy", "New York", .5, .53, 1),
    "zofia": ("Zofia's Hideout", "New York", .67, .5, .65),
    "edison": ("Hotel Edison", "New York", .47, .42, .55),
    "gutter": ("The Gutter", "New York", .42, .45, .89),
    "marketbar": ("Market Bar and Brewery", "New York", .48, .58, .89),
    "comedy13": ("Comedy Club 13", "Lausanne", .5, .55, .8),
    "flanagans": ("Flanagan's", "Geneva", .5, .6, .7),
    "catrin": ("El Catrín", "Geneva", .62, .68, .76),
    "diff": ("Diff Sociobar", "Lausanne", .5, .47, .8),
    "rooftop": ("Rooftop 105", "Geneva", .5, .57, 1),
    "porche": ("Le Porche", "Lausanne", .5, .53, 1),
    "note97": ("97Note", "Valletta, Malta", .5, .74, 1),
    "flavors": ("Flavors", "Malta", .5, .4, 1),
}
SLIDES = [
    ["stand"], ["broadway"], ["nycc", "rodneys"], ["stmarks"], ["buddha"], ["silvana"], ["ottos"],
    ["whiskey", "uprose"], ["skywise", "local"], ["eastville", "flop"], ["metro", "easy"],
    ["laughpack", "salzy"], ["zofia", "edison", "gutter", "marketbar"],
    ["comedy13"], ["flanagans", "catrin"], ["diff", "rooftop"], ["porche"], ["note97", "flavors"],
]


def font(name, size):
    return ImageFont.truetype(str(HERE / "fonts" / name), size)


def anton(size):
    return font("Anton-Regular.ttf", size)


def barlow(size):
    return font("BarlowCondensed-SemiBold.ttf", size)


def crop(key, w, h):
    _, _, cx, cy, frac = ROOMS[key]
    img = Image.open(HERE / "src" / f"{key}.jpg").convert("RGB")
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


def cover():
    page = Image.new("RGB", (W, H), BLACK)
    keys = list(ROOMS)
    cols, tile_w, tile_h, g = 5, 212, 176, 5
    band_top, band_h = 3 * (tile_h + g), H - 6 * (tile_h + g) + g
    for i, key in enumerate(keys):
        r, c = divmod(i, cols)
        y = r * (tile_h + g) + (band_h if r >= 3 else 0)
        page.paste(crop(key, tile_w, tile_h), (c * (tile_w + g), y))
    draw = ImageDraw.Draw(page)
    draw.text((40, band_top + 128), "EVERY PLACE I DID", font=anton(100), fill=CREAM, anchor="ls")
    draw.text((40, band_top + 243), "STAND-UP IN 2026", font=anton(100), fill=RED, anchor="ls")
    logo(page, 170, (W - 210, band_top + 14))
    draw.text((W - 40, band_top + 243), "@ARTEMISFUNNY", font=barlow(38), fill=CREAM, anchor="rs")
    return page


def list_slide():
    page = Image.new("RGB", (W, H), BLACK)
    draw = ImageDraw.Draw(page)
    groups = [("New York", [k for k in ROOMS if ROOMS[k][1] == "New York"]),
              ("Switzerland", [k for k in ROOMS if ROOMS[k][1] in ("Geneva", "Lausanne")]),
              ("Malta", [k for k in ROOMS if "Malta" in ROOMS[k][1]])]
    draw.text((60, 150), "THE WHOLE LIST", font=anton(92), fill=CREAM, anchor="ls")
    logo(page, 170, (W - 230, 34))
    y = 250
    for title, keys in groups:
        draw.text((60, y), title.upper(), font=anton(46), fill=RED, anchor="ls")
        y += 54
        rows = -(-len(keys) // 2)
        for i, key in enumerate(keys):
            c, r = divmod(i, rows)
            draw.text((60 + c * 500, y + r * 50), ROOMS[key][0], font=barlow(43), fill=CREAM, anchor="ls")
        y += rows * 50 + 40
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
    sheet = Image.new("RGB", (5 * 400, 4 * 500), "#444444")
    for i, page in enumerate(pages):
        sheet.paste(page.resize((392, 490), Image.LANCZOS), (i % 5 * 400 + 4, i // 5 * 500 + 5))
    sheet.save(out / "contact_sheet.jpg", quality=92)
    print(len(pages), "slides,", len(ROOMS), "rooms")


if __name__ == "__main__":
    main()
