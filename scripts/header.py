"""Draws assets/header-{dark,light}.svg from Profile.png (an ASCII portrait).

Needs Pillow and fontTools, plus a JetBrains Mono variable font:
    python scripts/header.py "/path/to/JetBrainsMono[wght].ttf"
"""
import sys
from html import escape
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

W, H = 1200, 440
CW, CH = 8, 14                 # size of one character in Profile.png
C0, C1, R0, R1 = 36, 132, 2, 66  # the part of the portrait to keep
RAMP = " .,:;clxokXdO0KN"
GAMMA = {"dark": 0.8, "light": 0.5}  # below 1 brings out the face
THEMES = {
    "dark": dict(ink="#f0f6fc", soft="#9198a1", accent="#ffb454", art="#e6b87a"),
    "light": dict(ink="#1f2328", soft="#59636e", accent="#a84b00", art="#5c3a17"),
}


def outline(font, text, x, y, size, track=0):
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    k = size / font["head"].unitsPerEm
    out = []
    for ch in text:
        g = glyphs[cmap[ord(ch)]]
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        out.append(pen.getCommands())
        x += g.width * k + track
    return "".join(out)


def portrait(theme):
    im = Image.open("Profile.png").convert("L")
    im = im.resize((im.width // CW, im.height // CH), Image.BOX)
    cells = [[im.getpixel((c, r)) for c in range(C0, C1)] for r in range(R0, min(R1, im.height))]
    top = sorted(v for row in cells for v in row)[-len(cells) * 8]
    rows = []
    for row in cells:
        s = ""
        for v in row:
            v = min(1, v / top) ** GAMMA[theme]
            if theme == "light":
                v = 1 - v
            s += RAMP[round(v * (len(RAMP) - 1))]
        rows.append(s)
    return rows


def draw(theme, bold, regular):
    t = THEMES[theme]
    rows = portrait(theme)
    aw = round(H * (C1 - C0) * CW / (len(rows) * CH))
    ax, step = W - aw, H / len(rows)
    art = "".join(
        f'<text x="{ax}" y="{(i + .8) * step:.1f}" textLength="{aw}">'
        f'{escape(r).replace(" ", "&#160;")}</text>'
        for i, r in enumerate(rows)
    )
    name = outline(bold, "Anas", 0, 172, 128, -5) + outline(bold, "Arfeen", 0, 296, 128, -5)
    role = outline(regular, "I build things that make", 4, 356, 25) + outline(
        regular, "their own decisions.", 4, 392, 25)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Anas Arfeen. I build things that make their own decisions.">
<style>
.a text{{font:700 {step * .98:.2f}px ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace;fill:{t["art"]}}}
.c{{animation:b 1.1s steps(1) infinite}}
@keyframes b{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.c{{animation:none}}}}
</style>
<g class="a">{art}</g>
<path d="{name}" fill="{t["ink"]}"/>
<path d="{role}" fill="{t["soft"]}"/>
<rect class="c" x="310" y="371" width="13" height="27" fill="{t["accent"]}"/>
</svg>
'''


path = sys.argv[1]
bold = instantiateVariableFont(TTFont(path), {"wght": 800})
regular = instantiateVariableFont(TTFont(path), {"wght": 400})
for theme in THEMES:
    open(f"assets/header-{theme}.svg", "w").write(draw(theme, bold, regular))
