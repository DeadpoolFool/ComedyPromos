"""2026 Comedy Wrapped: 16-slide IG carousel (1080x1350) for @artemisfunny.

Parody of this year's recap look, matched to the official 2026 press assets
(newsroom media kit share cards + feature GIFs): #1F1F1F grainy black, one
accent per card (coral, periwinkle or lime), glowing blurred ripple fields,
liquid iridescent swirls, wide heavy type. No logos or wordmarks of any brand.

Every number comes from stats.md (Workbook Shows tab, Notion Jokes DB,
Tape Rankings CSV 2026-10-07). Photos are resized/cropped only, never graded.

Run: NODE_PATH=$(npm root -g) python3 build.py  ->  out/wrapped_01.png ... wrapped_16.png
"""
from pathlib import Path
from PIL import Image
import subprocess

HERE = Path(__file__).parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
PHOTOS = Path("/mnt/project-files/photos/lbc-prelim-2026-10-17/picks")

# Sampled from the official 2026 summary share cards.
INK = "#1F1F1F"
CORAL, PERI, LIME = "#F7948B", "#A1A2F7", "#CDED74"
# Supporting glow colours seen in the ripple / swirl fields.
VIOLET, TEAL, ORANGE, MAGENTA = "#5B3DF5", "#58D6C9", "#FF8A3D", "#E85AD8"


def prep():
    """Resize only (no colour change)."""
    Image.open(PHOTOS / "95.jpg").convert("RGB").resize((720, 1280), Image.LANCZOS).save(HERE / "p95.jpg", quality=93)
    Image.open(PHOTOS / "93.jpg").convert("RGB").resize((1080, 607), Image.LANCZOS).save(HERE / "p93.jpg", quality=93)
    if not (HERE / "logo_white.png").exists():
        logo = Image.open(HERE.parent / "brand" / "logo_silhouette.png").convert("RGBA")
        px = logo.load()
        out = Image.new("RGBA", logo.size)
        po = out.load()
        for y in range(logo.size[1]):
            for x in range(logo.size[0]):
                r, g, b, a = px[x, y]
                po[x, y] = (255, 255, 255, 255) if (a > 0 and r < 128) else (0, 0, 0, 0)
        out.save(HERE / "logo_white.png")


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap');
* { margin:0; padding:0; box-sizing:border-box; }
body { width:1080px; height:1350px; overflow:hidden; position:relative; background:%(INK)s;
       font-family:'Archivo'; font-stretch:112%%; font-weight:600; }
.big { font-stretch:125%%; font-weight:800; letter-spacing:-0.035em; line-height:.92; }
.lab { font-stretch:112%%; font-weight:500; font-size:30px; }
.val { font-stretch:118%%; font-weight:800; letter-spacing:-0.02em; }
.c { position:absolute; left:70px; right:70px; text-align:center; z-index:5; text-shadow:0 0 28px #1F1F1F; }
.l { position:absolute; z-index:5; }
.field { position:absolute; z-index:1; }
.grain { position:absolute; inset:0; z-index:8; pointer-events:none; opacity:.22; mix-blend-mode:overlay; }
.top { position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between;
       align-items:center; z-index:9; font-size:24px; font-weight:700; font-stretch:115%%; }
.mark { width:84px; height:84px; border-radius:50%%; display:flex; align-items:center; justify-content:center; }
.mark img { width:54px; height:54px; object-fit:contain; }
.top span:first-child { background:#1F1F1Fcc; color:#fff; padding:12px 24px; border-radius:999px; }
.foot { text-shadow:0 0 14px #1F1F1F; position:absolute; bottom:44px; left:64px; right:64px; display:flex; justify-content:space-between;
        font-size:24px; font-weight:700; z-index:9; opacity:.85; }
.src { position:absolute; bottom:88px; left:64px; right:64px; font-size:18px; font-weight:500;
       line-height:1.35; z-index:9; opacity:.6; color:#fff; text-align:center; }
""" % dict(INK=INK)

GRAIN = """<svg class="grain" width="1080" height="1350"><filter id="n"><feTurbulence type="fractalNoise"
baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<rect width="100%" height="100%" filter="url(#n)"/></svg>"""


def page(acc, body, src=""):
    # src is kept for reference only (see stats.md); it is never printed on the post.
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
body {{ color:{acc}; }}</style></head><body>
{body}
<div class="top"><span>2026 Comedy Wrapped</span><span class="mark" style="background:{acc}"><img src="logo_ink.png"></span></div>

<div class="foot"><span>@artemisfunny</span><span>__N__/__T__</span></div>
{GRAIN}
</body></html>"""


# ---- fields (all CSS/SVG, blurred like the real glow art) ----
def ripple(c1, c2, cy="115%", top=0, h=1350, blur=26, fade="to top"):
    """Concentric glowing bands, as on the Listening Age cards."""
    return f"""<div class="field rip" style="left:-60px;right:-60px;top:{top}px;height:{h}px;
background:repeating-radial-gradient(ellipse 70% 52% at 50% {cy}, {INK} 0, {VIOLET} 55px, {c1} 95px, {c2} 120px, {VIOLET} 150px, {INK} 205px);
filter:blur({blur}px) saturate(1.2);-webkit-mask:linear-gradient({fade}, #000 35%, transparent 92%);"></div>"""


def glow(x, y, size, color, blur=90, op=.85):
    return (f'<div class="field glw" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;border-radius:50%;'
            f'background:{color};filter:blur({blur}px);opacity:{op};"></div>')


def swirl(top, h, seed=3, cols=(ORANGE, TEAL, VIOLET, LIME, MAGENTA, CORAL, PERI), scale=420, fade=True):
    """Liquid iridescent swirl, as on the summary share cards."""
    stops = "".join(f'<stop offset="{i/(len(cols)*2-1):.3f}" stop-color="{cols[i % len(cols)]}"/>'
                    for i in range(len(cols) * 2))
    mask = "-webkit-mask:linear-gradient(to bottom, #000 70%, transparent 100%);" if fade else ""
    return f"""<svg class="field swl" style="left:0;top:{top}px;{mask}" width="1080" height="{h}" viewBox="0 0 1080 {h}">
<defs><linearGradient id="sg{seed}" x1="0" y1="0" x2="1" y2="1" spreadMethod="reflect" gradientTransform="scale(.35)">{stops}</linearGradient>
<filter id="sw{seed}" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".0035" numOctaves="2" seed="{seed}"/>
<feDisplacementMap in="SourceGraphic" scale="{scale}" xChannelSelector="R" yChannelSelector="G"/><feGaussianBlur stdDeviation="5"/></filter></defs>
<rect x="-200" y="-200" width="1480" height="{h+400}" fill="url(#sg{seed})" filter="url(#sw{seed})"/></svg>"""


def heart(x, y, size, rot=0, seed=1):
    """Glossy iridescent heart (stand-in for the 3D chrome objects)."""
    d = "M50 90 L11 51 A22 22 0 0 1 50 16 A22 22 0 0 1 89 51 Z"
    return f"""<svg class="field obj" style="left:{x}px;top:{y}px;transform:rotate({rot}deg);z-index:3;filter:drop-shadow(0 0 40px {MAGENTA}88);"
width="{size}" height="{size}" viewBox="0 0 100 100"><defs>
<linearGradient id="h{seed}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CORAL}"/><stop offset=".35" stop-color="{MAGENTA}"/>
<stop offset=".55" stop-color="#2B1C3A"/><stop offset=".75" stop-color="{TEAL}"/><stop offset="1" stop-color="{LIME}"/></linearGradient>
<radialGradient id="hs{seed}" cx=".32" cy=".3" r=".35"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>
<path d="{d}" fill="url(#h{seed})"/><path d="{d}" fill="url(#hs{seed})"/></svg>"""


def globe(x, y, size, seed=7):
    """Iridescent planet, as on the Audio Twin cards."""
    r = size / 2
    return f"""<div class="field obj" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;border-radius:50%;overflow:hidden;
box-shadow:0 0 120px {LIME}55, inset -60px -40px 120px #000c;z-index:2;">
{swirl(0, size, seed, (TEAL, "#1B2B5A", LIME, PERI, "#0E3B3A", MAGENTA), 260, False).replace('width="1080"', f'width="{size}"').replace('viewBox="0 0 1080', f'viewBox="0 0 {size}')}
</div>"""


def ranks(rows, x, y, w, size=44, gap=1.32, num=True):
    lines = "".join(f'<div style="display:flex;gap:22px;"><span style="width:40px;opacity:.9">{i}</span><span>{t}</span>'
                    f'{f"<span style=margin-left:auto;opacity:.6>{n}</span>" if n is not None else ""}</div>'
                    for i, (t, n) in enumerate(rows, 1))
    return f'<div class="l val" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:{gap};">{lines}</div>'


S = []

# 1. Cover: summary-share style photo on a swirl
S.append(page(LIME, f"""
{swirl(0, 860, 3)}
<img class="l" src="p95.jpg" style="left:240px;top:170px;width:600px;height:600px;object-fit:cover;object-position:50% 30%;z-index:4;">
<div class="c big" style="top:860px;font-size:118px;">Your 2026<br>Comedy<br>Wrapped</div>
<div class="c lab" style="top:1200px;color:#fff;">Artem Mashkov. Let's look back at your year on stage.</div>
"""))

# 2. Shows
S.append(page(PERI, f"""
{ripple(LIME, PERI, "112%", 0, 1350)}
<div class="c val" style="top:220px;font-size:52px;">This year you hit the stage</div>
<div class="c big" style="top:330px;font-size:420px;text-shadow:0 0 60px {VIOLET};">101</div>
<div class="c val" style="top:740px;font-size:72px;">times</div>
<div class="c lab" style="top:860px;color:#fff;font-size:36px;line-height:1.4;">56 in the US. 43 in Switzerland. 2 in Malta.<br>That's 3 countries.</div>
""", "Jan 1 to Dec 3, 2026. Confirmed shows only."))

# 3. Stage time
S.append(page(CORAL, f"""
{ripple(CORAL, ORANGE, "-12%", 0, 900, fade="to bottom")}
<div class="c val" style="top:420px;font-size:52px;">You spent</div>
<div class="c big" style="top:510px;font-size:300px;text-shadow:0 0 60px {ORANGE}88;">630+</div>
<div class="c val" style="top:810px;font-size:56px;">minutes on stage</div>
<div class="c lab" style="top:920px;color:#fff;font-size:36px;line-height:1.4;">That's 10.5 hours.<br>Your longest set: 14 min at<br>Expat Comedy Night, Geneva, Sep 17.</div>
""", "Measured off tape on 90 of 101 shows in 2026. The other 11 aren't counted, so the real total is higher."))

# 4. Rooms
S.append(page(LIME, f"""
{glow(560, -200, 700, VIOLET, 120, .7)}{glow(-200, 900, 600, LIME, 140, .35)}
<div class="l val" style="left:70px;top:200px;font-size:52px;">You played</div>
<div class="l big" style="left:62px;top:270px;font-size:300px;">22</div>
<div class="l val" style="left:70px;top:560px;font-size:52px;">different rooms</div>
<div class="l lab" style="left:70px;top:680px;">Top Rooms</div>
{ranks([("Flanagan's", 17), ("The Buddha Room", 15), ("Comedy Club 13", 15), ("The Stand", 14), ("NY Comedy Club", 9)], 70, 730, 900, 50)}
""", "Shows per room, 2026."))

# 5. Comedy place
S.append(page(LIME, f"""
{swirl(0, 760, 11, (TEAL, "#0D3B2E", LIME, "#1B2B5A", PERI, TEAL), 380)}
<div class="c val" style="top:760px;font-size:44px;">Your comedy place</div>
<div class="c big" style="top:840px;font-size:104px;">An Irish pub in Switzerland</div>
<div class="c lab" style="top:1110px;color:#fff;font-size:36px;">Flanagan's, Geneva. You played it 17 times.</div>
""", "Your most-played room in the 2026 shows log."))

# 6. Top joke
S.append(page(CORAL, f"""
{glow(140, 120, 800, MAGENTA, 160, .45)}{glow(300, 260, 480, CORAL, 120, .5)}
<div class="c val" style="top:220px;font-size:48px;">Your top joke of 2026</div>
<div class="c big" style="top:320px;font-size:124px;">Both of the Bad Guys</div>
<div class="c big" style="top:740px;font-size:170px;color:#fff;">8.13</div>
<div class="c val" style="top:910px;font-size:44px;">laughs a minute</div>
<div class="c lab" style="top:1030px;color:#fff;font-size:36px;">Runner-up: Safe Word, 7.94</div>
""", "Tape score = average laughs/min of the 3 best taped deliveries (2 minimum). Both scores come only from 2026 tapes (through Oct 7)."))

# 7. Most played
S.append(page(PERI, f"""
{ripple(PERI, TEAL, "118%", 500, 850)}
<div class="l val" style="left:70px;top:200px;font-size:52px;">Your most-played joke</div>
<div class="l big" style="left:64px;top:280px;font-size:160px;">ChatKGB</div>
<div class="l val" style="left:70px;top:500px;font-size:48px;color:#fff;">You told it at 28 shows.</div>
<div class="l lab" style="left:70px;top:660px;">Top Jokes</div>
{ranks([("ChatKGB", 28), ("Swiss French Breakup", 26), ("Safe Word", 25), ("Unsustainable", 24)], 70, 710, 900, 50)}
""", "2026 shows each joke is logged on in Notion (taped and analysed shows only)."))

# 8. Top genre
S.append(page(LIME, f"""
{glow(420, -160, 820, TEAL, 150, .45)}{glow(-240, 700, 700, VIOLET, 150, .55)}
<div class="l val" style="left:70px;top:200px;font-size:52px;">Your top genre</div>
<div class="l big" style="left:64px;top:280px;font-size:200px;">Political</div>
<div class="l lab" style="left:70px;top:560px;">Top Genres</div>
{ranks([("Political", 14), ("General", 13), ("Russian", 11), ("Spicy", 11), ("Swiss", 11), ("Dark", 10)], 70, 610, 900, 48)}
<div class="l lab" style="left:70px;top:1070px;color:#fff;font-size:36px;">Russian came close. Which is also political.</div>
""", "Active jokes (Tested + Workshopping) by theme, Notion. Plus 4 more in Russian."))

# 9. Joke bank
S.append(page(CORAL, f"""
{ripple(CORAL, MAGENTA, "50%", 0, 1350, 34, "to bottom")}
<div class="field" style="inset:0;background:radial-gradient(circle at 50% 50%, {INK}ee 0, {INK}aa 30%, transparent 60%);"></div>
<div class="c val" style="top:330px;font-size:52px;">Your joke bank grew to</div>
<div class="c big" style="top:420px;font-size:330px;">238</div>
<div class="c lab" style="top:770px;color:#fff;font-size:38px;line-height:1.45;">79 Tested. 54 Raw.<br>47 Premises. 30 Workshopping.</div>
<div class="c val" style="top:960px;font-size:44px;">79 of them made it to the stage.</div>
""", "Notion Jokes DB, Dec 3, 2026. Counts jokes, bits and premises (incl. 28 retired)."))

# 10. Longest laugh + top show (summary-share two-column layout)
S.append(page(PERI, f"""
{swirl(0, 560, 21, (VIOLET, PERI, MAGENTA, TEAL, "#2A1E6B", CORAL), 360)}
<div class="l lab" style="left:70px;top:620px;">Longest Laugh</div>
<div class="l big" style="left:66px;top:670px;font-size:150px;">15.5 sec</div>
<div class="l val" style="left:70px;top:830px;font-size:38px;color:#fff;">Dangerous Hug<br>New York Comedy Club, Apr 5</div>
<div class="l lab" style="left:70px;top:980px;">Top-Rated Show</div>
<div class="l big" style="left:66px;top:1030px;font-size:110px;">9.1/10</div>
<div class="l val" style="left:520px;top:1040px;font-size:38px;color:#fff;line-height:1.25;">Management Showcase<br>The Stand, Jan 24</div>
""", "Longest laugh: Studio tape analysis. Show rating: Studio 1-10 score in the Workbook shows log."))

# 11. Stage status (Sound Status)
S.append(page(PERI, f"""
{glow(190, 100, 700, VIOLET, 140, .75)}
{heart(380, 170, 320, -8, 1)}{heart(220, 420, 170, 14, 2)}{heart(700, 430, 150, -16, 3)}
<div class="c val" style="top:720px;font-size:44px;">Your stage status</div>
<div class="c big" style="top:790px;font-size:96px;">Long-Distance Relationship</div>
<div class="c lab" style="top:1090px;color:#fff;font-size:34px;line-height:1.4;">New York <b>56</b>. Switzerland <b>43</b>. Malta <b>2</b>.<br>You made it work across 3 countries.</div>
""", "Shows by country, 2026 shows log."))

# 12. Comedy twin (Audio Twin)
S.append(page(LIME, f"""
{glow(150, 200, 800, "#1E5B2F", 160, .8)}
{globe(250, 150, 580, 7)}
<div class="c val" style="top:800px;font-size:46px;">Don't freak out, but<br>you have a comedy twin</div>
<div class="c big" style="top:940px;font-size:140px;">Sam Morril</div>
<div class="c lab" style="top:1110px;color:#fff;font-size:34px;">Dark one-liners. Flat delivery. No wasted words.</div>
""", "Your craft twin from your own study list."))

# 13. Year as a book
S.append(page(CORAL, f"""
{glow(200, 160, 700, MAGENTA, 160, .4)}
<div class="c val" style="top:170px;font-size:48px;">Your year as a book</div>
<div class="l" style="left:270px;top:270px;width:540px;height:780px;border-radius:8px 20px 20px 8px;overflow:hidden;z-index:4;
  box-shadow:inset 22px 0 0 rgba(0,0,0,.25), 0 30px 80px #000a;">
  {swirl(0, 780, 31, (CORAL, ORANGE, MAGENTA, PERI, TEAL, LIME), 300, False).replace('width="1080"', 'width="540"')}
  <div style="position:absolute;z-index:2;inset:0;background:linear-gradient(to bottom, transparent 30%, {INK}dd 62%);"></div>
  <div style="position:absolute;z-index:3;left:56px;right:40px;top:390px;color:#fff;">
    <div class="lab" style="font-size:22px;letter-spacing:.12em;text-transform:uppercase;color:{CORAL};">A memoir</div>
    <div class="big" style="font-size:66px;margin-top:14px;">All of the Bad Guys</div>
    <div class="lab" style="font-size:24px;margin-top:22px;line-height:1.3;">One Russian-Jewish-American's year on stage</div>
  </div>
  <div class="val" style="position:absolute;z-index:3;bottom:40px;left:56px;font-size:26px;color:{CORAL};">Artem Mashkov</div>
</div>
""", "Titled after your top joke of 2026."))

# 14. Stage age (Listening Age)
S.append(page(PERI, f"""
{ripple(LIME, PERI, "-8%", 0, 1350, 26, "to bottom")}
<div class="c val" style="top:470px;font-size:52px;">New year, new stage age?</div>
<div class="c big" style="top:560px;font-size:400px;text-shadow:0 0 70px {VIOLET};">1</div>
<div class="c lab" style="top:960px;color:#fff;font-size:36px;line-height:1.4;">16 months since your first time on stage.<br>101 shows this year alone.</div>
""", "Doing stand-up since July 28, 2025."))

# 15. Highlight
S.append(page(CORAL, f"""
{glow(100, 600, 900, MAGENTA, 170, .35)}
<img class="l" src="p93.jpg" style="left:64px;top:180px;width:952px;height:535px;border-radius:24px;">
<div class="l lab" style="left:70px;top:770px;">Your highlight of 2026</div>
<div class="l big" style="left:66px;top:820px;font-size:92px;">Laughing Buddha Festival Finalist</div>
<div class="l lab" style="left:70px;top:1050px;color:#fff;font-size:34px;line-height:1.4;">Prelims, quarters, semis, final. The Buddha Room, Nov 5.<br>Thanks for an amazing year. See you in 2027.</div>
"""))

# 16. Summary share card
S.append(page(CORAL, f"""
{swirl(0, 640, 5)}
<img class="l" src="p95.jpg" style="left:290px;top:150px;width:500px;height:500px;object-fit:cover;object-position:50% 28%;z-index:4;">
<div class="l lab" style="left:70px;top:720px;">Top Rooms</div>
{ranks([("Flanagan's", None), ("Buddha Room", None), ("Comedy Club 13", None), ("The Stand", None), ("NY Comedy Club", None)], 70, 765, 460, 34, 1.4)}
<div class="l lab" style="left:560px;top:720px;">Top Jokes</div>
{ranks([("ChatKGB", None), ("Swiss Breakup", None), ("Safe Word", None), ("Unsustainable", None)], 560, 765, 460, 34, 1.4)}
<div class="l lab" style="left:70px;top:1030px;">Shows</div>
<div class="l big" style="left:66px;top:1075px;font-size:84px;">101</div>
<div class="l lab" style="left:560px;top:1030px;">Top Genre</div>
<div class="l big" style="left:556px;top:1075px;font-size:84px;">Political</div>
"""))

S = [h.replace("__N__", f"{k:02d}").replace("__T__", f"{len(S):02d}") for k, h in enumerate(S, 1)]


def main():
    prep()
    for f in OUT.glob("wrapped_*.png"):
        f.unlink()
    for i, html in enumerate(S, 1):
        (HERE / f"_s{i:02d}.html").write_text(html, encoding="utf-8")
    subprocess.run(["node", str(HERE / "render.js"), str(HERE), str(len(S))], check=True)
    for f in HERE.glob("_s*.html"):
        f.unlink()


if __name__ == "__main__":
    main()
