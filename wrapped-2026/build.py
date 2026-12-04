"""2026 Comedy Wrapped: 10-slide IG carousel (1080x1350) for @artemisfunny.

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

# Streaming-recap palette (no logos or wordmarks from any brand)
GREEN, BLACK, PINK, LILAC, LIME, ORANGE, BLUE, WHITE = (
    "#1ED760", "#121212", "#FF5FA2", "#C9B6FF", "#E8FF5A", "#FF6B35", "#2D46B9", "#FFFFFF")
TOTAL = 10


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
@import url('https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;700;800;900&display=swap');
* { margin:0; padding:0; box-sizing:border-box; }
body { width:1080px; height:1350px; overflow:hidden; position:relative; font-family:'Inter Tight'; font-weight:700; }
.big { font-weight:900; letter-spacing:-0.045em; line-height:.86; }
.h { font-weight:800; letter-spacing:-0.02em; }
.logo { position:absolute; top:52px; right:60px; width:92px; z-index:9; }
.kicker { position:absolute; top:66px; left:64px; font-size:26px; font-weight:800; letter-spacing:-0.01em; z-index:9; }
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
body {{ background:{bg}; color:{fg}; }}</style></head><body>
<img class="logo" src="logo_{logo}.png">
<div class="kicker">2026 Comedy Wrapped</div>
{body}
{f'<div class="src">{src}</div>' if src else ''}
<div class="foot"><span>@artemisfunny</span><span>{n:02d}/{TOTAL:02d}</span></div>
</body></html>"""


# ---- graphics (inline SVG) ----
def svg(x, y, w, h, inner, rot=0, vb=None):
    vb = vb or f"0 0 {w} {h}"
    return (f'<svg class="g" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)" width="{w}" height="{h}" '
            f'viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')


def blob(x, y, size, color, rot=0):
    d = ("M421,301Q402,402,301,444Q200,486,113,410Q26,334,47,217Q68,100,184,62"
         "Q300,24,370,112Q440,200,421,301Z")
    return svg(x, y, size, size, f'<path d="{d}" fill="{color}"/>', rot, "0 0 480 480")


def rings(x, y, size, color, n=6, sw=18):
    c = size / 2
    inner = "".join(f'<circle cx="{c}" cy="{c}" r="{c - sw/2 - i*(c/n)}" fill="none" stroke="{color}" stroke-width="{sw}"/>'
                    for i in range(n) if c - sw/2 - i*(c/n) > 0)
    return svg(x, y, size, size, inner)


def squiggle(x, y, w, color, sw=26, amp=40, waves=5, rot=0):
    seg = w / waves
    d = f"M0,{amp+sw}"
    for i in range(waves):
        d += f" q{seg/4},{-amp*2} {seg/2},0 t{seg/2},0"
    return svg(x, y, w, amp*2 + sw*2, f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>', rot)


def burst(x, y, size, color, points=16, rot=0):
    import math
    c = size / 2
    pts = []
    for i in range(points * 2):
        r = c if i % 2 == 0 else c * 0.72
        a = math.pi * i / points
        pts.append(f"{c + r*math.cos(a):.1f},{c + r*math.sin(a):.1f}")
    return svg(x, y, size, size, f'<polygon points="{" ".join(pts)}" fill="{color}"/>', rot)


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
{rings(560, -180, 620, BLACK, 5, 14)}
{squiggle(40, 1080, 520, BLACK, 22, 30, 4)}
<img class="z" src="p95.jpg" style="right:64px;top:190px;width:450px;height:800px;border-radius:28px;border:8px solid {BLACK};">
<div class="z big" style="left:56px;top:170px;font-size:280px;">20<br>26</div>
<div class="z big" style="left:60px;top:650px;font-size:110px;">Comedy<br>Wrapped</div>
<div class="z h" style="left:64px;top:910px;font-size:40px;line-height:1.1;">Annual report.<br>Declassified.</div>
<div class="z h" style="right:64px;top:1020px;font-size:34px;">Artem Mashkov</div>
""", 1, logo="black"))

# 2. Shows
SLIDES.append(page(BLACK, WHITE, f"""
{rings(520, 520, 760, PINK, 7, 22)}
<div class="z h" style="left:64px;top:190px;font-size:54px;">This year you did</div>
<div class="z big" style="left:44px;top:270px;font-size:540px;color:{GREEN};">102</div>
<div class="z big" style="left:64px;top:760px;font-size:130px;">shows</div>
<div class="z h" style="left:64px;top:920px;font-size:44px;line-height:1.3;">
<span class="big" style="font-size:66px;color:{GREEN};">56</span> in the US<br>
<span class="big" style="font-size:66px;color:{PINK};">44</span> in Switzerland<br>
<span class="big" style="font-size:66px;color:{LILAC};">2</span> in Malta</div>
""", 2, src="Jan 1 to Dec 3, 2026. Confirmed shows only."))

# 3. Stage time
SLIDES.append(page(PINK, BLACK, f"""
{soundbars(64, 640, 952, 220, BLACK, [.3,.55,.8,.45,1,.7,.35,.9,.6,.4,.85,.5,.95,.65,.3,.75,.55,.9,.4,.6])}
{blob(700, -160, 520, LIME, 40)}
<div class="z h" style="left:64px;top:190px;font-size:54px;">Minutes on stage</div>
<div class="z big" style="left:44px;top:260px;font-size:400px;">630+</div>
<div class="z big" style="left:64px;top:900px;font-size:100px;">10.5 hours</div>
<div class="z h" style="left:64px;top:1020px;width:950px;font-size:40px;line-height:1.2;">
Longest set: 23.2 min,<br>hosting an open mic in Geneva.</div>
""", 3, src="Measured off tape on 90 of 102 shows in 2026. The other 12 aren't counted, so the real total is higher.", logo="black"))

# 4. Rooms
SLIDES.append(page(BLUE, WHITE, f"""
{burst(640, 120, 420, LIME, 14, 8)}
{squiggle(-40, 560, 700, GREEN, 22, 26, 6)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Rooms played</div>
<div class="z big" style="left:44px;top:240px;font-size:340px;">22+</div>
<div class="z big" style="left:735px;top:265px;font-size:56px;color:{BLACK};text-align:center;width:220px;line-height:1;">top<br>rooms<br>&darr;</div>
<div class="z" style="left:64px;top:690px;">
{pillbars([("Flanagan's", 17), ("The Buddha Room", 15), ("Comedy Club 13", 15), ("The Stand", 14), ("NY Comedy Club", 9)], 17, 560, [GREEN, PINK, LIME, LILAC, ORANGE], WHITE)}
</div>
""", 4, src="Shows per room, 2026. 22 rooms in the log, plus your second Malta show."))

# 5. Joke bank
SLIDES.append(page(LIME, BLACK, f"""
{blob(620, -200, 640, ORANGE, 0)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Jokes in the bank</div>
<div class="z big" style="left:44px;top:240px;font-size:400px;">238</div>
<div class="z" style="left:64px;top:660px;">
{pillbars([("Tested", 79), ("Raw", 54), ("Premises", 47), ("Workshopping", 30)], 79, 560, [BLACK]*4, BLACK)}
</div>
<style>.z .pill .big {{ color:{LIME} !important; }}</style>
<div class="z h" style="left:64px;top:1110px;font-size:42px;">79 of them tested on stage.</div>
""", 5, src="Notion Jokes DB, Dec 3, 2026. Counts jokes, bits and premises (incl. 28 retired).", logo="black"))

# 6. #1 on tape
SLIDES.append(page(BLACK, WHITE, f"""
{burst(560, 360, 600, GREEN, 18, 0)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your #1 joke on tape</div>
<div class="z big" style="left:60px;top:260px;font-size:150px;color:{PINK};">Both of<br>the bad<br>guys</div>
<div class="z big" style="left:640px;top:560px;width:440px;text-align:center;font-size:150px;color:{BLACK};">8.13</div>
<div class="z h" style="left:640px;top:700px;width:440px;text-align:center;font-size:36px;color:{BLACK};">laughs a minute</div>
<div class="z h" style="left:64px;top:930px;font-size:44px;line-height:1.3;">Runner-up</div>
<div class="z big" style="left:60px;top:1000px;font-size:96px;color:{GREEN};">Safe Word <span style="color:{WHITE};font-size:72px;">7.94</span></div>
""", 6, src="Tape score = average laughs/min of the 3 best taped deliveries (2 minimum). Both scores come only from 2026 tapes (through Oct 7)."))

# 7. Most played
SLIDES.append(page(ORANGE, BLACK, f"""
{rings(640, -230, 560, BLACK, 9, 10)}
<svg class="g" style="left:870px;top:0px" width="100" height="100"><circle cx="50" cy="50" r="50" fill="{PINK}"/></svg>
{squiggle(40, 830, 1000, PINK, 24, 28, 7)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Most played</div>
<div class="z big" style="left:56px;top:300px;font-size:200px;">ChatKGB</div>
<div class="z h" style="left:64px;top:690px;font-size:46px;"><span class="big" style="font-size:110px;">28</span> shows. Comrade-approved.</div>
<div class="z h" style="left:64px;top:960px;font-size:42px;line-height:1.4;">
2&nbsp; Swiss French Breakup <span style="opacity:.55">26</span><br>
3&nbsp; Safe Word <span style="opacity:.55">25</span><br>
4&nbsp; Unsustainable <span style="opacity:.55">24</span></div>
""", 7, src="2026 shows each joke is logged on in Notion (taped and analysed shows only).", logo="black"))

# 8. Top genre
GEN = [("Political", 14, GREEN), ("General", 13, PINK), ("Russian", 11, LIME), ("Spicy", 11, ORANGE), ("Swiss", 11, WHITE), ("Dark", 10, BLACK)]
SLIDES.append(page(LILAC, BLACK, f"""
{blob(560, -180, 620, PINK, 60)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Your top genre</div>
<div class="z big" style="left:52px;top:250px;font-size:200px;">Political</div>
<div class="z" style="left:64px;top:500px;">
{pillbars([(g, v) for g, v, _ in GEN], 14, 600, [c for _, _, c in GEN], BLACK, label_w=230, h=70)}
</div>
<style>.z .pill:nth-child(1) {{}}</style>
<div class="z h" style="left:64px;top:1080px;width:950px;font-size:46px;line-height:1.15;">
Followed closely by Russian.<br>Which is also political.</div>
""", 8, src="Active jokes (Tested + Workshopping) by theme, Notion. Plus 4 more in Russian.", logo="black"))

# 9. Longest laugh / quietest
SLIDES.append(page(GREEN, BLACK, f"""
<div class="g" style="left:0;top:690px;width:1080px;height:660px;background:{BLACK};"></div>
{burst(720, 140, 330, PINK, 12, 10)}
<div class="z h" style="left:64px;top:170px;font-size:54px;">Longest laugh</div>
<div class="z big" style="left:44px;top:250px;font-size:300px;">15.5<span style="font-size:130px"> sec</span></div>
<div class="z h" style="left:64px;top:560px;font-size:42px;">Dangerous Hug. New York Comedy Club, Apr 5.</div>
<div class="z h" style="left:64px;top:770px;font-size:54px;color:{WHITE};">Top-rated show</div>
<div class="z big" style="left:60px;top:850px;font-size:130px;color:{PINK};">9.1 / 10</div>
<div class="z h" style="left:64px;top:1000px;font-size:44px;color:{WHITE};line-height:1.25;">
Management Showcase, The Stand, Jan 24.</div>
<style>.foot, .src {{ color:{WHITE}; }}</style>
""", 9, src="Longest laugh: Studio tape analysis. Show rating: Studio 1-10 score in the Workbook shows log.", logo="black"))

# 10. Credit + outro
SLIDES.append(page(BLACK, WHITE, f"""
<img class="z" src="p93.jpg" style="left:64px;top:150px;width:952px;height:535px;border-radius:28px;">
<div class="z h" style="left:64px;top:740px;font-size:40px;color:{GREEN};">Highlight of the year</div>
<div class="z big" style="left:60px;top:800px;font-size:112px;">Laughing Buddha<br>Festival Finalist</div>
<div class="z h" style="left:64px;top:1020px;width:950px;font-size:40px;line-height:1.2;">
Prelims, quarters, semis, final.<br>The Buddha Room, Nov 5.</div>
<div class="z h" style="left:64px;top:1170px;font-size:34px;color:{GREEN};">See you in 2027 &middot; artemmashkov.com</div>
""", 10))


def main():
    prep()
    for i, html in enumerate(SLIDES, 1):
        (HERE / f"_s{i:02d}.html").write_text(html, encoding="utf-8")
    subprocess.run(["node", str(HERE / "render.js"), str(HERE), str(len(SLIDES))], check=True)
    for f in HERE.glob("_s*.html"):
        f.unlink()


if __name__ == "__main__":
    main()
