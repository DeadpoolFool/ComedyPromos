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

RED, CREAM, BLACK, INK = "#df2731", "#efe6d2", "#0d0d0d", "#1a1a1a"
TOTAL = 10


def prep():
    """Resize only (no crop, no color change) so the page stays light."""
    Image.open(PHOTOS / "95.jpg").convert("RGB").resize((720, 1280), Image.LANCZOS).save(HERE / "p95.jpg", quality=93)
    Image.open(PHOTOS / "93.jpg").convert("RGB").resize((1080, 607), Image.LANCZOS).save(HERE / "p93.jpg", quality=93)
    logo = Image.open(HERE.parent / "brand" / "logo_silhouette.png").convert("RGBA")
    for name, rgb in (("logo_cream.png", (0xEF, 0xE6, 0xD2)), ("logo_black.png", (0x0D, 0x0D, 0x0D))):
        px = logo.load()
        out = Image.new("RGBA", logo.size)
        po = out.load()
        for y in range(logo.size[1]):
            for x in range(logo.size[0]):
                r, g, b, a = px[x, y]
                # silhouette = dark pixels; keep the mic as a hole
                po[x, y] = (*rgb, 255) if (a > 0 and r < 128) else (0, 0, 0, 0)
        out.save(HERE / name)


CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@500;600;700&family=Space+Mono:wght@400;700&display=swap');
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:1350px; overflow:hidden; position:relative; font-family:'Barlow Condensed'; }}
.anton {{ font-family:'Anton'; text-transform:uppercase; line-height:.9; }}
.mono {{ font-family:'Space Mono'; font-weight:700; text-transform:uppercase; letter-spacing:2px; }}
.logo {{ position:absolute; top:52px; right:60px; width:96px; z-index:9; }}
.kicker {{ position:absolute; top:62px; left:64px; font-size:24px; z-index:9; }}
.foot {{ position:absolute; bottom:48px; left:64px; right:64px; display:flex; justify-content:space-between;
         font-size:20px; z-index:9; }}
.src {{ position:absolute; bottom:92px; left:64px; right:64px; font-family:'Space Mono'; font-size:17px;
        line-height:1.45; z-index:9; opacity:.75; }}
.shape {{ position:absolute; z-index:0; }}
.z {{ position:relative; z-index:2; }}
"""


def page(bg, fg, body, n, src="", logo="cream", kicker="2026 COMEDY WRAPPED"):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
body {{ background:{bg}; color:{fg}; }}</style></head><body>
<img class="logo" src="logo_{logo}.png">
<div class="kicker mono">{kicker}</div>
{body}
{f'<div class="src">{src}</div>' if src else ''}
<div class="foot mono"><span>@artemisfunny</span><span>{n:02d} / {TOTAL:02d}</span></div>
</body></html>"""


def bars(rows, fg, bar, maxv, width=560, unit=""):
    out = []
    for label, val, note in rows:
        w = max(40, int(width * val / maxv))
        out.append(f"""<div style="display:flex;align-items:center;margin:0 0 22px;">
  <div style="width:330px;font-size:40px;font-weight:600;line-height:1.05;">{label}</div>
  <div style="height:58px;width:{w}px;background:{bar};"></div>
  <div class="anton" style="font-size:52px;margin-left:18px;">{val}{unit}</div>
  {f'<div style="font-size:26px;margin-left:12px;opacity:.8">{note}</div>' if note else ''}
</div>""")
    return "".join(out)


SLIDES = []

# 1. Cover
SLIDES.append(page(RED, CREAM, f"""
<div class="shape" style="left:-160px;bottom:-160px;width:760px;height:760px;border-radius:50%;background:{BLACK};"></div>
<div class="shape" style="right:0;top:0;width:470px;height:1350px;background:{CREAM};"></div>
<img class="z" src="p95.jpg" style="position:absolute;right:64px;top:190px;width:540px;height:960px;border:10px solid {BLACK};">
<div class="z anton" style="position:absolute;left:64px;top:180px;font-size:250px;color:{CREAM};">20<br>26</div>
<div class="z anton" style="position:absolute;left:64px;top:660px;font-size:96px;line-height:.95;">Comedy<br>Wrapped</div>
<div class="z" style="position:absolute;left:64px;top:900px;width:400px;font-size:40px;font-weight:600;line-height:1.1;">
Annual report.<br>Declassified.</div>
<div class="z mono" style="position:absolute;left:64px;top:1180px;font-size:24px;">Artem Mashkov</div>
""", 1, logo="black"))

# 2. Shows
SLIDES.append(page(CREAM, BLACK, f"""
<div class="shape" style="right:-220px;top:250px;width:760px;height:760px;border-radius:50%;background:{RED};"></div>
<div class="z" style="position:absolute;left:64px;top:190px;font-size:52px;font-weight:600;">This year you did</div>
<div class="z anton" style="position:absolute;left:52px;top:250px;font-size:520px;">101</div>
<div class="z anton" style="position:absolute;left:64px;top:740px;font-size:120px;">shows</div>
<div class="z" style="position:absolute;left:64px;top:900px;font-size:44px;font-weight:600;line-height:1.25;">
<span class="anton" style="font-size:60px;">56</span> in the US<br>
<span class="anton" style="font-size:60px;">44</span> in Switzerland<br>
<span class="anton" style="font-size:60px;">1</span> in Malta. Nobody knows why.</div>
""", 2, src="Jan 1 to Dec 3, 2026. Confirmed shows only.", logo="black"))

# 3. Stage time
SLIDES.append(page(BLACK, CREAM, f"""
<div class="shape" style="left:0;top:560px;width:1080px;height:300px;background:{RED};"></div>
<div class="z" style="position:absolute;left:64px;top:190px;font-size:52px;font-weight:600;">Minutes on stage</div>
<div class="z anton" style="position:absolute;left:52px;top:250px;font-size:430px;">630+</div>
<div class="z anton" style="position:absolute;left:64px;top:690px;font-size:92px;color:{CREAM};">10.5 hours</div>
<div class="z" style="position:absolute;left:64px;top:900px;width:900px;font-size:44px;font-weight:600;line-height:1.2;">
Longest set: <span class="anton" style="font-size:56px;color:{RED};">23.2 min</span><br>
Hosting an open mic in Geneva.<br>Nobody could stop you. You were the host.</div>
""", 3, src="Measured off tape on 90 of 101 shows. The other 11 aren't counted, so the real total is higher."))

# 4. Rooms
SLIDES.append(page(RED, CREAM, f"""
<div class="z" style="position:absolute;left:64px;top:170px;font-size:52px;font-weight:600;">Rooms played</div>
<div class="z anton" style="position:absolute;left:52px;top:230px;font-size:300px;color:{BLACK};">22</div>
<div class="z" style="position:absolute;left:64px;top:600px;font-size:44px;font-weight:600;margin-bottom:24px;">Your top rooms</div>
<div class="z" style="position:absolute;left:64px;top:680px;">
{bars([("Flanagan's, Geneva", 17, ""), ("The Buddha Room", 15, ""), ("Comedy Club 13", 15, ""), ("The Stand", 14, ""), ("New York Comedy Club", 9, "")], CREAM, BLACK, 17, width=420)}
</div>
""", 4, src="Shows per room, 2026.", logo="black"))

# 5. Joke bank
SLIDES.append(page(CREAM, BLACK, f"""
<div class="shape" style="left:0;top:0;width:1080px;height:640px;background:{BLACK};"></div>
<div class="z" style="position:absolute;left:64px;top:170px;font-size:52px;font-weight:600;color:{CREAM};">Jokes in the bank</div>
<div class="z anton" style="position:absolute;left:52px;top:230px;font-size:360px;color:{RED};">238</div>
<div class="z" style="position:absolute;left:64px;top:700px;">
{bars([("Tested", 79, ""), ("Workshopping", 30, ""), ("Raw", 54, ""), ("Premises", 47, ""), ("Retired", 28, "")], BLACK, RED, 79, width=430)}
</div>
<div class="z" style="position:absolute;left:64px;top:1130px;font-size:40px;font-weight:600;">28 retired. Survived by their premises.</div>
""", 5, src="Notion Jokes DB, Dec 3. Counts jokes, bits and premises.", logo="cream"))

# 6. #1 on tape
SLIDES.append(page(BLACK, CREAM, f"""
<div class="shape" style="right:-300px;top:-300px;width:900px;height:900px;border-radius:50%;background:{RED};"></div>
<div class="z" style="position:absolute;left:64px;top:170px;font-size:52px;font-weight:600;">Your #1 joke on tape</div>
<div class="z anton" style="position:absolute;left:64px;top:250px;font-size:170px;">Both of<br>the bad<br>guys</div>
<div class="z" style="position:absolute;left:64px;top:770px;"><span class="anton" style="font-size:110px;color:{RED};">8.13</span>
<span style="font-size:44px;font-weight:600;"> laughs a minute</span></div>
<div class="z" style="position:absolute;left:64px;top:930px;font-size:38px;font-weight:600;line-height:1.35;">
2. Safe Word <span style="opacity:.6">7.94</span><br>
3. Multi Nationality Disorder <span style="opacity:.6">7.69</span><br>
4. Bad Weather <span style="opacity:.6">7.59</span><br>
5. ChatKGB <span style="opacity:.6">7.34</span></div>
""", 6, src="Tape score = average laughs/min of the 3 best taped deliveries (2 minimum). Studio analysis, 34 taped sets through Oct 7."))

# 7. Most played
SLIDES.append(page(RED, BLACK, f"""
<div class="shape" style="left:0;bottom:0;width:1080px;height:520px;background:{CREAM};"></div>
<div class="z" style="position:absolute;left:64px;top:170px;font-size:52px;font-weight:600;color:{CREAM};">Most played</div>
<div class="z anton" style="position:absolute;left:64px;top:250px;font-size:210px;color:{CREAM};">Safe<br>Word</div>
<div class="z" style="position:absolute;left:64px;top:690px;font-size:46px;font-weight:600;color:{CREAM};">
<span class="anton" style="font-size:96px;color:{BLACK};">32</span> shows. Nobody used it.</div>
<div class="z" style="position:absolute;left:64px;top:900px;font-size:40px;font-weight:600;line-height:1.4;">
2. ChatKGB <span style="opacity:.6">31</span><br>
3. Gay Featuring Diddy <span style="opacity:.6">26</span><br>
4. Swiss French Breakup <span style="opacity:.6">26</span></div>
""", 7, src="Shows each joke is logged on in Notion (taped and analysed shows only).", logo="black"))

# 8. Top theme
SLIDES.append(page(CREAM, BLACK, f"""
<div class="shape" style="left:-120px;top:420px;width:620px;height:620px;background:{RED};transform:rotate(12deg);"></div>
<div class="z" style="position:absolute;left:64px;top:170px;font-size:52px;font-weight:600;">Your top genre</div>
<div class="z anton" style="position:absolute;left:52px;top:250px;font-size:230px;">Political</div>
<div class="z" style="position:absolute;left:560px;top:520px;font-size:42px;font-weight:600;line-height:1.45;">
Political <b>14</b><br>General <b>13</b><br>Russian <b>11</b><br>Spicy <b>11</b><br>Swiss <b>11</b><br>Dark <b>10</b></div>
<div class="z" style="position:absolute;left:64px;top:1080px;width:950px;font-size:44px;font-weight:600;line-height:1.2;">
Followed closely by Russian.<br>Which is also political.</div>
""", 8, src="Active jokes (Tested + Workshopping) by theme, Notion. Plus 4 more in Russian.", logo="black"))

# 9. Biggest laugh / quietest
SLIDES.append(page(BLACK, CREAM, f"""
<style>.foot {{ color:{BLACK}; }}</style>
<div class="shape" style="left:0;top:700px;width:1080px;height:650px;background:{CREAM};"></div>
<div class="z" style="position:absolute;left:64px;top:170px;font-size:52px;font-weight:600;">Longest laugh</div>
<div class="z anton" style="position:absolute;left:52px;top:240px;font-size:300px;color:{RED};">15.5<span style=\"font-size:150px\"> sec</span></div>
<div class="z" style="position:absolute;left:64px;top:560px;font-size:44px;font-weight:600;">Dangerous Hug. New York Comedy Club, Apr 5.</div>
<div class="z" style="position:absolute;left:64px;top:770px;font-size:52px;font-weight:600;color:{BLACK};">Quietest joke</div>
<div class="z anton" style="position:absolute;left:64px;top:840px;font-size:150px;color:{BLACK};">Swiss Racism</div>
<div class="z" style="position:absolute;left:64px;top:1010px;font-size:44px;font-weight:600;color:{BLACK};">
<span class="anton" style="font-size:72px;color:{RED};">0.97</span> laughs a minute.<br>Huge in Geneva. Allegedly.</div>
""", 9, src="", ))

# 10. Credit + outro
SLIDES.append(page(RED, CREAM, f"""
<img class="z" src="p93.jpg" style="position:absolute;left:0;top:150px;width:1080px;height:607px;">
<div class="z mono" style="position:absolute;left:64px;top:800px;font-size:26px;">Highlight of the year</div>
<div class="z anton" style="position:absolute;left:64px;top:850px;font-size:112px;line-height:.95;">Laughing Buddha<br>Festival Finalist</div>
<div class="z" style="position:absolute;left:64px;top:1080px;width:950px;font-size:40px;font-weight:600;line-height:1.2;">
Knocked out in the quarter-final. Came back through the wild card. Very hard to get rid of.</div>
<div class="z mono" style="position:absolute;left:64px;top:1210px;font-size:24px;color:{BLACK};">See you in 2027 · artemmashkov.com</div>
""", 10, logo="black", kicker="2026 COMEDY WRAPPED"))


def main():
    prep()
    for i, html in enumerate(SLIDES, 1):
        (HERE / f"_s{i:02d}.html").write_text(html, encoding="utf-8")
    subprocess.run(["node", str(HERE / "render.js"), str(HERE), str(len(SLIDES))], check=True)
    for f in HERE.glob("_s*.html"):
        f.unlink()


if __name__ == "__main__":
    main()
