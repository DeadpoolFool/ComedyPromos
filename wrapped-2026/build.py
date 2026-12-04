"""2026 Comedy Wrapped: 15-slide IG carousel (1080x1350) for @artemisfunny.

Every number comes from stats.md (Workbook Shows tab, Notion Jokes DB,
Tape Rankings CSV 2026-10-07). Photos are resized only, never graded.

Run: python3 build.py (needs Node + playwright; render.js screenshots)  ->  out/wrapped_01.png ... wrapped_10.png
"""
from pathlib import Path
from PIL import Image
import subprocess

HERE = Path(__file__).parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
PHOTOS = Path("/mnt/project-files/photos/lbc-prelim-2026-10-17/picks")

# 2026 recap look (secondhand description: ice blue, periwinkle and coral blends,
# heavy narrow slanted caps, globe + topographic contours). No logos or wordmarks.
# Old names kept so slide code reads the same: GREEN = ice, PINK = coral, etc.
GREEN, BLACK, PINK, LILAC, LIME, ORANGE, BLUE, WHITE = (
    "#BDEFF6", "#141A3F", "#FF7F6E", "#A3ACFF", "#E4FAFC", "#FFB39C", "#5A62E6", "#FFFFFF")

# Each flat background becomes a soft blend, like the 2026 artwork.
GRAD = {
    GREEN: f"linear-gradient(160deg, #E4FAFC 0%, {GREEN} 38%, {LILAC} 100%)",
    PINK: f"linear-gradient(165deg, #FFD0C4 0%, {PINK} 45%, #B9A2F0 100%)",
    LILAC: f"linear-gradient(150deg, #D9F5FA 0%, {LILAC} 55%, #FF9E8C 100%)",
    LIME: f"linear-gradient(170deg, #F4FDFE 0%, {GREEN} 55%, #FFC4B4 100%)",
    ORANGE: f"linear-gradient(155deg, #FFE1D6 0%, {ORANGE} 40%, {LILAC} 100%)",
    BLUE: f"linear-gradient(160deg, #7C85FF 0%, {BLUE} 50%, #2A2F8F 100%)",
    BLACK: f"radial-gradient(120% 80% at 85% 10%, #3A3F9E 0%, {BLACK} 55%), {BLACK}",
}


def prep():
    """Resize only (no crop, no color change) so the page stays light."""
    Image.open(PHOTOS / "95.jpg").convert("RGB").resize((720, 1280), Image.LANCZOS).save(HERE / "p95.jpg", quality=93)
    Image.open(PHOTOS / "93.jpg").convert("RGB").resize((1080, 607), Image.LANCZOS).save(HERE / "p93.jpg", quality=93)
    logo = Image.open(HERE.parent / "brand" / "logo_silhouette.png").convert("RGBA")
    for name, rgb in (("logo_white.png", (0xFF, 0xFF, 0xFF)), ("logo_black.png", (0x12, 0x12, 0x12))):
        px = logo.load()
        out = Image.new("RGBA", logo.size)
        po = out.load()
        for y in range(logo.size[1]):
            for x in range(logo.size[0]):
                r, g, b, a = px[x, y]
                # silhouette = dark pixels; keep the mic as a hole
                po[x, y] = (*rgb, 255) if (a > 0 and r < 128) else (0, 0, 0, 0)
        out.save(HERE / name)


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Fira+Sans+Extra+Condensed:ital,wght@1,800;1,900&family=Fira+Sans+Condensed:wght@500;600;700&display=swap');
* { margin:0; padding:0; box-sizing:border-box; }
body { width:1080px; height:1350px; overflow:hidden; position:relative; font-family:'Fira Sans Condensed'; font-weight:600; }
.big { font-family:'Fira Sans Extra Condensed'; font-style:italic; font-weight:900; text-transform:uppercase; letter-spacing:-0.01em; line-height:.84; }
.h { font-weight:700; letter-spacing:-0.005em; }
.logo { position:absolute; top:52px; right:60px; width:92px; z-index:9; }
.kicker { position:absolute; top:66px; left:64px; font-size:30px; font-family:'Fira Sans Extra Condensed'; font-style:italic; font-weight:900; text-transform:uppercase; letter-spacing:.02em; z-index:9; }
.foot { position:absolute; bottom:46px; left:64px; right:64px; display:flex; justify-content:space-between;
        font-size:24px; font-weight:800; z-index:9; }
.src { position:absolute; bottom:92px; left:64px; right:64px; font-size:19px; font-weight:500;
       line-height:1.35; z-index:9; opacity:.8; }
.g { position:absolute; z-index:0; }
.z { position:absolute; z-index:2; }
.pill { border-radius:999px; }
"""


def page(bg, fg, body, n, src="", logo="white"):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
body {{ background:{GRAD.get(bg, bg)}; color:{fg}; }}</style></head><body>
<img class="logo" src="logo_{logo}.png">
<div class="kicker">2026 Comedy Wrapped</div>
{body}
{f'<div class="src">{src}</div>' if src else ''}
<div class="foot"><span>@artemisfunny</span><span>__N__/__T__</span></div>
</body></html>"""


# ---- graphics (inline SVG) ----
def svg(x, y, w, h, inner, rot=0, vb=None):
    vb = vb or f"0 0 {w} {h}"
    return (f'<svg class="g" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)" width="{w}" height="{h}" '
            f'viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')


def _wobble(c, r, seed, amp=0.11, pts=140):
    """Closed contour around (c, c): radius wobbles like a map isoline."""
    import math
    out = []
    for i in range(pts + 1):
        a = 2 * math.pi * i / pts
        k = 1 + amp * (math.sin(3 * a + seed) * .55 + math.sin(5 * a + seed * 1.7) * .3 + math.sin(2 * a - seed) * .25)
        out.append(f"{c + r*k*math.cos(a):.1f},{c + r*k*math.sin(a):.1f}")
    return "M" + " L".join(out) + "Z"


def blob(x, y, size, color, rot=0, n=9, sw=3):
    """Topographic contour stack (replaces the old blob)."""
    c = size / 2
    inner = "".join(f'<path d="{_wobble(c, c*0.92*(1 - i/n), rot/20 + i*0.35)}" fill="none" stroke="{color}" stroke-width="{sw}"/>'
                    for i in range(n))
    return svg(x, y, size, size, inner, rot)


def rings(x, y, size, color, n=6, sw=18):
    """Wireframe globe (replaces the old rings)."""
    c = size / 2; r = c - sw
    sw = max(3, sw / 3)
    g = [f'<circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw*1.6}"/>']
    for k in range(1, n):
        rx = r * abs(__import__("math").cos(k * 3.14159 / (2 * n)))
        g.append(f'<ellipse cx="{c}" cy="{c}" rx="{rx:.1f}" ry="{r}" fill="none" stroke="{color}" stroke-width="{sw}"/>')
    for k in range(-n + 2, n - 1):
        yy = c + r * k / (n - 1)
        hw = (r*r - (yy - c)**2) ** .5
        g.append(f'<ellipse cx="{c}" cy="{yy:.1f}" rx="{hw:.1f}" ry="{hw*0.12:.1f}" fill="none" stroke="{color}" stroke-width="{sw}"/>')
    return svg(x, y, size, size, "".join(g), -18)


def squiggle(x, y, w, color, sw=26, amp=40, waves=5, rot=0):
    """Three parallel contour lines across the slide."""
    import math
    h = amp * 2 + sw * 6
    paths = []
    for j in range(3):
        pts = [f"{t:.1f},{amp + sw + j*sw*1.6 + amp*0.8*math.sin(t/w*waves*math.pi + j*0.6) + amp*0.3*math.sin(t/w*waves*2.3*math.pi):.1f}"
               for t in range(0, int(w) + 1, 8)]
        paths.append(f'<path d="M{" L".join(pts)}" fill="none" stroke="{color}" stroke-width="{max(3, sw/5):.0f}" stroke-linecap="round"/>')
    return svg(x, y, w, h, "".join(paths), rot)


def burst(x, y, size, color, points=16, rot=0):
    """Solid planet with contour lines (replaces the old starburst)."""
    c = size / 2
    lines = "".join(f'<path d="{_wobble(c, c*0.8*(1 - i/7), i*0.5 + rot/10, 0.09)}" fill="none" stroke="#141A3F" stroke-opacity=".18" stroke-width="3"/>'
                    for i in range(6))
    return svg(x, y, size, size, f'<circle cx="{c}" cy="{c}" r="{c}" fill="{color}"/>{lines}', rot)


def soundbars(x, y, w, h, color, heights):
    n = len(heights); bw = w / n * 0.62; gap = w / n
    inner = "".join(f'<rect x="{i*gap:.1f}" y="{h - h*v:.1f}" width="{bw:.1f}" height="{h*v:.1f}" rx="{bw/2:.1f}" fill="{color}"/>'
                    for i, v in enumerate(heights))
    return svg(x, y, w, h, inner)


def pillbars(rows, maxv, width, colors, fg, label_w=340, h=64):
    out = []
    for (label, val), col in zip(rows, colors):
        w = max(h, int(width * val / maxv))
        out.append(f"""<div style="display:flex;align-items:center;margin:0 0 20px;">
  <div class="h" style="width:{label_w}px;font-size:38px;color:{fg};">{label}</div>
  <div class="pill" style="height:{h}px;width:{w}px;background:{col};display:flex;align-items:center;justify-content:flex-end;padding-right:22px;">
    <span class="big" style="font-size:44px;color:{WHITE if col in (BLACK, BLUE) else BLACK};">{val}</span></div>
</div>""")
    return "".join(out)


SLIDES = []

# 1. Cover
SLIDES.append(page(GREEN, BLACK, f"""
{blob(-200, 760, 720, PINK, 20)}
{rings(600, -300, 600, BLACK, 5, 14)}
{squiggle(40, 1080, 520, BLACK, 22, 30, 4)}
<img class="z" src="p95.jpg" style="right:64px;top:190px;width:450px;height:800px;border-radius:28px;border:8px solid {BLACK};">
<div class="z big" style="left:56px;top:150px;font-size:240px;">20<br>26</div>
<div class="z big" style="left:60px;top:600px;font-size:92px;">Your<br>Comedy<br>Wrapped</div>
<div class="z h" style="left:64px;top:930px;font-size:40px;line-height:1.1;">Let's look back at<br>your year on stage.</div>
<div class="z h" style="right:64px;top:1020px;font-size:34px;">Artem Mashkov</div>
""", 1, logo="black"))

# 2. Shows
SLIDES.append(page(BLACK, WHITE, f"""
{rings(520, 520, 760, PINK, 7, 22)}
<div class="z h" style="left:64px;top:190px;font-size:54px;">This year you hit the stage</div>
<div class="z big" style="left:44px;top:270px;font-size:540px;color:{GREEN};">101</div>
<div class="z big" style="left:64px;top:760px;font-size:130px;">times</div>
<div class="z h" style="left:64px;top:900px;font-size:44px;line-height:1.25;">
<span class="big" style="font-size:66px;color:{GREEN};">56</span> in the US<br>
<span class="big" style="font-size:66px;color:{PINK};">43</span> in Switzerland<br>
<span class="big" style="font-size:66px;color:{LILAC};">2</span> in Malta<br>That's 3 countries.</div>
""", 2, src="Jan 1 to Dec 3, 2026. Confirmed shows only."))

# 3. Stage time
SLIDES.append(page(PINK, BLACK, f"""
{soundbars(64, 620, 952, 200, BLACK, [.3,.55,.8,.45,1,.7,.35,.9,.6,.4,.85,.5,.95,.65,.3,.75,.55,.9,.4,.6])}
{blob(700, -160, 520, LIME, 40)}
<div class="z h" style="left:64px;top:190px;font-size:54px;">You spent</div>
<div class="z big" style="left:44px;top:260px;font-size:400px;">630+</div>
<div class="z big" style="left:64px;top:890px;font-size:64px;">minutes on stage.<br>That's 10.5 hours.</div>
<div class="z h" style="left:64px;top:1060px;width:950px;font-size:40px;line-height:1.2;">
Your longest set: 14 min at<br>Expat Comedy Night, Geneva, Sep 17.</div>
""", 3, src="Measured off tape on 90 of 101 shows in 2026. The other 11 aren't counted, so the real total is higher.", logo="black"))

# 4. Rooms
SLIDES.append(page(BLUE, WHITE, f"""
{burst(640, 120, 420, LIME, 14, 8)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">You played</div>
<div class="z big" style="left:44px;top:240px;font-size:340px;">22</div>
<div class="z h" style="left:64px;top:560px;font-size:54px;">different rooms. Your top rooms:</div>
<div class="z big" style="left:735px;top:290px;font-size:64px;color:{BLACK};text-align:center;width:220px;line-height:1;">3<br>countries</div>
<div class="z" style="left:64px;top:690px;">
{pillbars([("Flanagan's", 17), ("The Buddha Room", 15), ("Comedy Club 13", 15), ("The Stand", 14), ("NY Comedy Club", 9)], 17, 560, [GREEN, PINK, LIME, LILAC, ORANGE], WHITE)}
</div>
""", 4, src="Shows per room, 2026."))

# 5. Joke bank
SLIDES.append(page(LIME, BLACK, f"""
{blob(620, -200, 640, ORANGE, 0)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your joke bank grew to</div>
<div class="z big" style="left:44px;top:240px;font-size:400px;">238</div>
<div class="z" style="left:64px;top:660px;">
{pillbars([("Tested", 79), ("Raw", 54), ("Premises", 47), ("Workshopping", 30)], 79, 560, [BLACK]*4, BLACK)}
</div>
<style>.z .pill .big {{ color:{LIME} !important; }}</style>
<div class="z h" style="left:64px;top:1110px;font-size:42px;">79 of them made it to the stage.</div>
""", 5, src="Notion Jokes DB, Dec 3, 2026. Counts jokes, bits and premises (incl. 28 retired).", logo="black"))

# 6. #1 on tape
SLIDES.append(page(BLACK, WHITE, f"""
{burst(560, 360, 600, GREEN, 18, 0)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your top joke of 2026</div>
<div class="z big" style="left:60px;top:260px;font-size:150px;color:{PINK};">Both of<br>the bad<br>guys</div>
<div class="z big" style="left:640px;top:560px;width:440px;text-align:center;font-size:150px;color:{BLACK};">8.13</div>
<div class="z h" style="left:640px;top:700px;width:440px;text-align:center;font-size:36px;color:{BLACK};">laughs a minute</div>
<div class="z h" style="left:64px;top:930px;font-size:44px;line-height:1.3;">Your runner-up</div>
<div class="z big" style="left:60px;top:1000px;font-size:96px;color:{GREEN};">Safe Word <span style="color:{WHITE};font-size:72px;">7.94</span></div>
""", 6, src="Tape score = average laughs/min of the 3 best taped deliveries (2 minimum). Both scores come only from 2026 tapes (through Oct 7)."))

# 7. Most played
SLIDES.append(page(ORANGE, BLACK, f"""
{rings(660, 420, 420, BLACK, 7, 10)}
{squiggle(40, 830, 1000, PINK, 24, 28, 7)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your most-played joke</div>
<div class="z big" style="left:56px;top:300px;font-size:200px;">ChatKGB</div>
<div class="z h" style="left:64px;top:690px;font-size:46px;">You told it at <span class="big" style="font-size:110px;">28</span> shows.</div>
<div class="z h" style="left:64px;top:960px;font-size:42px;line-height:1.4;">
2&nbsp; Swiss French Breakup <span style="opacity:.55">26</span><br>
3&nbsp; Safe Word <span style="opacity:.55">25</span><br>
4&nbsp; Unsustainable <span style="opacity:.55">24</span></div>
""", 7, src="2026 shows each joke is logged on in Notion (taped and analysed shows only).", logo="black"))

# 8. Top genre
GEN = [("Political", 14, GREEN), ("General", 13, PINK), ("Russian", 11, LIME), ("Spicy", 11, ORANGE), ("Swiss", 11, WHITE), ("Dark", 10, BLACK)]
SLIDES.append(page(LILAC, BLACK, f"""
{blob(560, -180, 620, PINK, 60)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your top genre was</div>
<div class="z big" style="left:52px;top:250px;font-size:200px;">Political</div>
<div class="z" style="left:64px;top:500px;">
{pillbars([(g, v) for g, v, _ in GEN], 14, 600, [c for _, _, c in GEN], BLACK, label_w=230, h=70)}
</div>
<style>.z .pill:nth-child(1) {{}}</style>
<div class="z h" style="left:64px;top:1080px;width:950px;font-size:46px;line-height:1.15;">
Russian came close.<br>Which is also political.</div>
""", 8, src="Active jokes (Tested + Workshopping) by theme, Notion. Plus 4 more in Russian.", logo="black"))

# 9. Longest laugh / quietest
SLIDES.append(page(GREEN, BLACK, f"""
<div class="g" style="left:0;top:690px;width:1080px;height:660px;background:{BLACK};"></div>
{burst(800, 150, 240, PINK, 12, 10)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your longest laugh lasted</div>
<div class="z big" style="left:44px;top:250px;font-size:300px;">15.5<span style="font-size:130px"> sec</span></div>
<div class="z h" style="left:64px;top:560px;font-size:42px;">Dangerous Hug. New York Comedy Club, Apr 5.</div>
<div class="z h" style="left:64px;top:770px;font-size:54px;color:{WHITE};">Your top-rated show</div>
<div class="z big" style="left:60px;top:850px;font-size:130px;color:{PINK};">9.1 / 10</div>
<div class="z h" style="left:64px;top:1000px;font-size:44px;color:{WHITE};line-height:1.25;">
Management Showcase, The Stand, Jan 24.</div>
<style>.foot, .src {{ color:{WHITE}; }}</style>
""", 9, src="Longest laugh: Studio tape analysis. Show rating: Studio 1-10 score in the Workbook shows log.", logo="black"))

# 10. Credit + outro
SLIDES.append(page(BLACK, WHITE, f"""
<img class="z" src="p93.jpg" style="left:64px;top:150px;width:952px;height:535px;border-radius:28px;">
<div class="z h" style="left:64px;top:740px;font-size:40px;color:{GREEN};">Your highlight of 2026</div>
<div class="z big" style="left:60px;top:800px;font-size:112px;">Laughing Buddha<br>Festival Finalist</div>
<div class="z h" style="left:64px;top:1020px;width:950px;font-size:40px;line-height:1.2;">
Prelims, quarters, semis, final.<br>The Buddha Room, Nov 5.</div>
<div class="z h" style="left:64px;top:1170px;font-size:34px;color:{GREEN};">Thanks for an amazing year. See you in 2027.</div>
""", 10))

# ---- parody of this year's recap features ----
HEART = '<path d="M50 88 L12 50 A22 22 0 0 1 50 18 A22 22 0 0 1 88 50 Z" fill="{c}"/>'

# Comedy Place (spin on "Listening Place")
SLIDES.append(page(ORANGE, BLACK, f"""
{rings(620, 640, 560, BLACK, 7, 12)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your comedy place is</div>
<div class="z big" style="left:56px;top:250px;font-size:150px;line-height:.9;">An Irish pub<br>in Switzer&shy;land</div>
<div class="z h" style="left:64px;top:760px;width:560px;font-size:44px;line-height:1.2;">Flanagan's, Geneva.<br>You played it <span class="big" style="font-size:80px;">17</span> times.</div>
""", 0, src="Your most-played room in the 2026 shows log.", logo="black"))

# Stage Status (spin on "Sound Status")
SLIDES.append(page(PINK, BLACK, f"""
{svg(720, 170, 290, 290, HEART.format(c=BLACK), -8, "0 0 100 100")}
{svg(820, 1000, 200, 200, HEART.format(c=LIME), 12, "0 0 100 100")}
{svg(690, 1110, 130, 130, HEART.format(c=WHITE), -18, "0 0 100 100")}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your stage status</div>
<div class="z big" style="left:56px;top:290px;font-size:158px;">Long-<br>Distance<br>Relation&shy;ship</div>
<div class="z h" style="left:64px;top:900px;width:950px;font-size:44px;line-height:1.3;">
New York 56. Switzerland 43. Malta 2.<br>You made it work across 3 countries.</div>
""", 0, src="Shows by country, 2026 shows log.", logo="black"))

# Comedy Twin (spin on "Audio Twin")
SLIDES.append(page(LILAC, BLACK, f"""
{burst(640, 820, 400, GREEN, 16, 0)}
{blob(700, 560, 260, PINK, 30)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Meet your comedy twin</div>
<div class="z big" style="left:56px;top:250px;font-size:200px;">Sam<br>Morril</div>
<div class="z h" style="left:64px;top:690px;width:900px;font-size:46px;line-height:1.25;">Dark one-liners.<br>Flat delivery.<br>No wasted words.</div>
""", 0, src="Your craft twin from your own study list.", logo="black"))

# Year as a Book
SLIDES.append(page(BLUE, WHITE, f"""
{squiggle(-40, 1080, 640, GREEN, 22, 26, 5)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your year as a book</div>
<div class="z" style="left:290px;top:290px;width:500px;height:700px;background:{LIME};border-radius:10px 22px 22px 10px;
  box-shadow:inset 26px 0 0 rgba(0,0,0,.18), 18px 18px 0 {BLACK};padding:70px 46px 0 70px;color:{BLACK};">
  <div class="h" style="font-size:26px;letter-spacing:.06em;text-transform:uppercase;">A memoir</div>
  <div class="big" style="font-size:96px;margin-top:26px;">Both of the Bad Guys</div>
  <div class="h" style="font-size:30px;margin-top:40px;line-height:1.2;">One Russian-Jewish-American's year on stage</div>
  <div class="h" style="position:absolute;bottom:44px;left:70px;font-size:30px;">Artem Mashkov</div>
</div>
""", 0, src="Titled after your top joke of 2026."))

# Stage Age (spin on "Listening Age")
SLIDES.append(page(GREEN, BLACK, f"""
{rings(600, -160, 600, BLACK, 6, 12)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your stage age is</div>
<div class="z big" style="left:44px;top:240px;font-size:620px;">1</div>
<div class="z h" style="left:64px;top:860px;width:950px;font-size:44px;line-height:1.25;">16 months since your first time on stage.<br>101 shows this year alone.</div>
""", 0, src="Doing stand-up since July 28, 2025.", logo="black"))

ORDER = [0, 1, 2, 3, 10, 5, 6, 7, 4, 8, 11, 12, 13, 14, 9]
SLIDES = [SLIDES[i] for i in ORDER]
SLIDES = [h.replace("__N__", f"{k:02d}").replace("__T__", f"{len(SLIDES):02d}") for k, h in enumerate(SLIDES, 1)]


def main():
    prep()
    for i, html in enumerate(SLIDES, 1):
        (HERE / f"_s{i:02d}.html").write_text(html, encoding="utf-8")
    subprocess.run(["node", str(HERE / "render.js"), str(HERE), str(len(SLIDES))], check=True)
    for f in HERE.glob("_s*.html"):
        f.unlink()


if __name__ == "__main__":
    main()
