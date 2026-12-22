"""9:16 animated story video of the 2026 Comedy Wrapped (parody of the 2026 recap stories).

Reuses the carousel slides from build.py: the background art is scaled up to fill
1080x1920, the text block sits in the middle 1350px, and elements animate in
(staggered rise, counting numbers, pulsing ripples, morphing swirls).
No audio: add a sound inside Instagram.

Run: NODE_PATH=$(npm root -g) python3 video.py  ->  out/wrapped_2026_story.mp4
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import build

HERE = build.HERE
FR = HERE / "frames"
FPS = 30

INTRO = build.page(build.PERI, f"""
{build.ripple(build.LIME, build.PERI, "-14%", 0, 480, 24, "to bottom")}
{build.ripple(build.LIME, build.PERI, "114%", 870, 480, 24, "to top")}
<div class="c big" style="top:560px;font-size:84px;">Buckle up,<br>Artem</div>
<div class="c lab" style="top:770px;color:#fff;font-size:38px;">Your year on stage is ready.</div>
""")

EXTRA_CSS = """
body { height:1920px !important; }
.layer { position:absolute; left:0; top:285px; width:1080px; height:1350px; }
.bgL { zoom:1.4222; top:0 !important; left:-160.3px; }
.bgL > :not(.field), .bgL > .obj, .bgL > .grain { visibility:hidden; }
.fgL > .field:not(.obj), .fgL > .grain { visibility:hidden; }
.grain2 { position:absolute; inset:0; z-index:8; pointer-events:none; opacity:.22; mix-blend-mode:overlay; }
"""

GRAIN2 = build.GRAIN.replace('class="grain" width="1080" height="1350"', 'class="grain2" width="1080" height="1920"').replace('id="n"', 'id="n2"').replace("url(#n)", "url(#n2)")

ANIM_JS = r"""
<script>
const fg = document.querySelector('.fgL');
const items = [...fg.children].filter(e => !e.classList.contains('grain') && !(e.classList.contains('field') && !e.classList.contains('obj'))
   && !e.classList.contains('top') && !e.classList.contains('foot') && !e.classList.contains('src'));
const baseT = new Map();
items.forEach(e => baseT.set(e, getComputedStyle(e).transform === 'none' ? '' : getComputedStyle(e).transform));
const counters = items.filter(e => e.classList.contains('big') && /^\d/.test(e.textContent.trim()))
  .map(e => { const s = e.textContent.trim(); const m = s.match(/^[\d,]+(\.\d+)?/)[0];
              return {e, num: parseFloat(m.replace(/,/g,'')), dec: (m.split('.')[1]||'').length, rest: s.slice(m.length)}; });
const fields = [...document.querySelectorAll('.bgL > .field')];
fields.forEach(f => baseT.set(f, f.style.transform || ''));
const disp = [...document.querySelectorAll('.bgL feDisplacementMap, .fgL .obj feDisplacementMap, .fgL .l feDisplacementMap')]
  .map(d => ({d, s: parseFloat(d.getAttribute('scale'))}));
const objRects = [...document.querySelectorAll('.fgL .obj rect, .fgL .l svg rect')];
const ease = x => 1 - Math.pow(1 - Math.min(Math.max(x, 0), 1), 3);
window.setT = (t, dur) => {
  items.forEach((e, i) => {
    const d = 0.35 + i * 0.32, p = ease((t - d) / 0.8);
    const out = ease((t - (dur - 0.35)) / 0.35);
    const big = e.classList.contains('big') || e.classList.contains('obj');
    e.style.opacity = p * (1 - out);
    const bob = e.classList.contains('obj') ? ` translateY(${Math.sin(t * 2.2 + i) * 10}px)` : '';
    e.style.transform = `${baseT.get(e)} translateY(${(1 - p) * 60}px) scale(${big ? 1 + (1 - p) * 0.12 : 1})${bob}`;
  });
  counters.forEach(c => { const i = items.indexOf(c.e), d = 0.35 + i * 0.32; const p = ease((t - d) / 1.5);
    c.e.textContent = (c.num * p).toFixed(c.dec) + c.rest; });
  fields.forEach((f, i) => {
    let tr = baseT.get(f);
    if (f.classList.contains('rip')) tr += ` scale(${1 + 0.05 * Math.sin(t * 1.6 + i)})`;
    else if (f.classList.contains('glw')) tr += ` translate(${Math.sin(t * 0.9 + i) * 40}px, ${Math.cos(t * 0.7 + i) * 30}px)`;
    else if (f.classList.contains('swl')) tr += ` scale(${1.02 + 0.02 * Math.sin(t)})`;
    f.style.transform = tr;
  });
  disp.forEach(({d, s}, i) => d.setAttribute('scale', (s * (1 + 0.35 * Math.sin(t * 0.9 + i))).toFixed(1)));
  objRects.forEach(r => r.setAttribute('x', (-200 - t * 25).toFixed(1)));
};
</script>"""


def to_story(html):
    head, rest = html.split("<body>", 1)
    inner = rest.rsplit("</body>", 1)[0]
    # The page counter means nothing in a video.
    inner = re.sub(r"<span>(\d\d/\d\d|__N__/__T__)</span>", "<span></span>", inner)
    head = head.replace("</style>", EXTRA_CSS + "</style>")
    return (f'{head}<body><div class="layer bgL">{inner}</div><div class="layer fgL">{inner}</div>'
            f'{GRAIN2}{ANIM_JS}</body></html>')


def duration(html):
    """Per card: time for everything to animate in, then enough to read it.

    Reading time counts the words a viewer reads (headline, value, lists),
    not the small source line, at ~4.5 words a second (numbers read fast), plus a beat."""
    n = html.count('class="c') + html.count('class="l')
    body = re.sub(r'<div class="src">.*?</div>|<div class="top">.*?</div>|<div class="foot">.*?</div>', "", html, flags=re.S)
    body = re.sub(r"<style>.*?</style>|<svg.*?</svg>|<script>.*?</script>", "", body, flags=re.S)
    words = len(re.sub(r"<[^>]+>", " ", body.split("<body>", 1)[-1]).split())
    return round(min(8.0, max(3.5, 0.8 + words / 4.5 + 1.2)), 2)


def main(only=None):
    build.prep()
    slides = [INTRO] + list(build.S)
    if FR.exists():
        shutil.rmtree(FR)
    FR.mkdir()
    jobs = []
    for i, html in enumerate(slides):
        if only is not None and i not in only:
            continue
        (HERE / f"_v{i:02d}.html").write_text(to_story(html), encoding="utf-8")
        jobs.append(f"{i}:{duration(html):.2f}")
    subprocess.run(["node", str(HERE / "video.js"), str(HERE), str(FPS), *jobs], check=True)
    for f in HERE.glob("_v*.html"):
        f.unlink()
    if only is None:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(FR / "f%05d.jpg"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-preset", "slow",
                        "-movflags", "+faststart", str(build.OUT / "wrapped_2026_story.mp4")], check=True)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or None)
