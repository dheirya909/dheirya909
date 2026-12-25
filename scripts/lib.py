"""Shared drawing kit. Text is converted to paths so GitHub shows the same type everywhere."""
import math, subprocess
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = Path(__file__).resolve().parent.parent
INK, PAPER, RED, STONE = "#171717", "#F2EFE7", "#B52C32", "#89877F"
W = 840
FONTS = {"black": "Inter Display:style=Black", "sans": "Inter:style=Medium",
         "serif": "Noto Serif CJK JP:style=Regular", "mono": "DejaVu Sans Mono:style=Book",
         "jp": "Noto Sans CJK JP:style=Bold"}

@lru_cache(None)
def font(key):
    out = subprocess.check_output(["fc-match", "-f", "%{file}|%{index}", FONTS[key]]).decode()
    path, idx = out.split("|")
    f = TTFont(path, fontNumber=int(idx))
    return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm

class SVG:
    def __init__(self, h, title, bg=PAPER, w=W):
        self.w, self.h, self.title, self.defs, self.body = w, h, title, {}, []
        if bg: self.rect(0, 0, w, h, bg)
    def add(self, s): self.body.append(s)
    def rect(self, x, y, w, h, fill=INK, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>')
    def line(self, x1, y1, x2, y2, c=INK, sw=1, extra=""):
        self.add(f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="{c}" stroke-width="{sw}" fill="none" {extra}/>')
    def circle(self, x, y, r, fill="none", c=INK, sw=1, extra=""):
        self.add(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{c}" stroke-width="{sw}" {extra}/>')
    def path(self, d, fill="none", c=INK, sw=1, extra=""):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{sw}" {extra}/>')
    def measure(self, s, size, key="sans", track=0):
        f, _, cmap, upm = font(key)
        return sum(f["hmtx"][cmap.get(ord(c), ".notdef")][0] * size / upm + track for c in s) - (track if s else 0)
    def text(self, x, y, s, size, key="sans", fill=INK, track=0, anchor="start", fit=None):
        if fit:
            while self.measure(s, size, key, track) > fit and size > 8: size -= 1
        f, gs, cmap, upm = font(key)
        width = self.measure(s, size, key, track)
        x -= width if anchor == "end" else width / 2 if anchor == "middle" else 0
        k = size / upm
        for ch in s:
            g = cmap.get(ord(ch), ".notdef")
            if ch != " ":
                gid = f"{key}{f.getGlyphID(g)}"
                if gid not in self.defs:
                    pen = SVGPathPen(gs); gs[g].draw(pen); self.defs[gid] = pen.getCommands()
                self.add(f'<use href="#{gid}" fill="{fill}" transform="translate({x:.1f} {y:g}) scale({k:.5f} {-k:.5f})"/>')
            x += f["hmtx"][g][0] * k + track
    def vertical(self, x, y, s, size, fill=INK, gap=1.15):
        for i, c in enumerate(s):
            self.text(x, y + i * size * gap, c, size, "jp", fill, anchor="middle")
    def register(self, x, y, c=INK):
        self.circle(x, y, 5, c=c); self.line(x-10, y, x+10, y, c); self.line(x, y-10, x, y+10, c)
    def save(self, rel):
        t = self.title.replace("&", "&amp;").replace("<", "&lt;")
        d = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.defs.items())
        p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img"><title>{t}</title><defs>{d}</defs>{"".join(self.body)}</svg>')

def mark(s, x, y, u, ink=INK, hole=PAPER, dot=RED):
    """The D monogram on a 100-unit grid: stem, half-disc, counter, seed."""
    s.add(f'<g transform="translate({x} {y}) scale({u/100})">')
    s.rect(0, 0, 18, 100, ink)
    s.path("M24 0H50A50 50 0 0 1 50 100H24Z", ink, "none")
    s.path("M24 24H50A26 26 0 0 1 50 76H24Z", hole, "none")
    s.circle(50, 50, 12, dot, "none")
    s.add("</g>")

def header(s, num, title, jp):
    s.rect(32, 28, 26, 6, RED)
    s.text(32, 82, title, 42, "black", track=-1)
    s.text(808, 52, num, 22, "mono", RED, anchor="end")
    s.text(808, 82, jp, 24, "jp", STONE, anchor="end")
    s.line(32, 102, 808, 102)
