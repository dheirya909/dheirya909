import json, math, random
from PIL import Image, ImageDraw
from lib import *

C = json.loads((ROOT/"config/profile.json").read_text())

def rose(cx, cy, R, k, turns, phase=0, n=500):
    pts = []
    for i in range(n+1):
        t = 2*math.pi*turns*i/n
        r = R*(.72+.28*math.cos(k*t+phase))
        pts.append(f"{cx+r*math.cos(t):.1f} {cy+r*math.sin(t):.1f}")
    return "M" + "L".join(pts) + "Z"

def orbit(s, cx, cy, R):
    s.circle(cx, cy, R*.86, RED, "none")
    for i in range(12):
        s.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{R*1.22}" ry="{R*.34}" fill="none" stroke="{INK}" stroke-width=".8" transform="rotate({i*15-20} {cx} {cy})"/>')
    s.circle(cx, cy, R*.30, PAPER, "none")
    s.circle(cx, cy, R*.11, INK, "none")

def hero():
    s = SVG(760, f'{C["name"]}, {C["identity"]}')
    s.text(32, 46, "ISSUE "+C["issue"], 18, "mono")
    s.text(808, 46, C["year"]+" EDITION", 18, "mono", anchor="end")
    s.line(32, 66, 808, 66)
    orbit(s, 430, 300, 165)
    mark(s, 36, 96, 92)
    s.vertical(776, 122, "実験と制作", 34)
    s.line(742, 96, 742, 500, STONE)
    for y in range(372, 497, 12):
        for x in range(36, 200, 12): s.circle(x, y, max(.4, 3.4*(1-(x-36)/170)), INK, "none")
    s.text(706, 494, "FIG. A / 12 ORBITS", 13, "mono", STONE, anchor="end")
    s.register(690, 110)
    s.text(24, 660, C["name"], 190, "black", track=-7, fit=792)
    s.line(32, 690, 808, 690)
    s.text(32, 730, C["identity"], 24, "sans", track=1.5, fit=590)
    s.circle(672, 722, 7, RED, "none", extra="")
    s.add(f'<circle cx="672" cy="722" r="7" fill="none" stroke="{RED}"><animate attributeName="r" values="7;15" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="3s" repeatCount="indefinite"/></circle>')
    s.text(808, 729, C["status"], 20, "mono", anchor="end", fit=115)
    s.save("assets/hero/hero-art.svg")

def generative():
    s = SVG(520, "Line study: interference field and orbital rose", INK)
    random.seed(1)
    for j in range(44):
        y = 30+j*10.6
        pts = []
        for x in range(0, 841, 8):
            bump = 46*math.exp(-((x-500)/130)**2 - ((y-250)/120)**2)
            pts.append(f"{x} {y - bump*math.sin(x/21+j/5) + 2.5*math.sin(x/67+j/3):.1f}")
        s.path("M"+"L".join(pts), c=STONE, sw=.8)
    s.circle(205, 260, 150, INK, "none")
    for i in range(9): s.path(rose(205, 260, 140-i*11, 7, 1, i*.35), c=PAPER, sw=.7)
    s.circle(205, 260, 12, RED, "none")
    s.rect(656, 0, 3, 520, RED)
    s.rect(690, 40, 118, 190, PAPER)
    s.vertical(749, 80, "観測記録", 30)
    s.rect(560, 468, 248, 34, INK)
    s.text(808, 492, "FIG. B / r = a + b cos 7θ", 15, "mono", PAPER, anchor="end")
    s.save("assets/hero/generative-art.svg")

def monogram():
    s = SVG(300, "D monogram", w=W)
    for x in range(60, 361, 25): s.line(x, 25, x, 275, STONE, .4)
    for y in range(25, 276, 25): s.line(60, y, 360, y, STONE, .4)
    mark(s, 135, 75, 150)
    s.circle(210, 150, 75, c=RED); s.line(135, 75, 285, 225, RED, .6)
    for i, (a, b, c) in enumerate([(INK, PAPER, RED), (PAPER, INK, RED), (RED, PAPER, INK)]):
        x = 420+i*132
        s.rect(x, 50, 120, 120, [PAPER, INK, RED][i], f'stroke="{INK}"' if i == 0 else "")
        ink, hole, dot = [(INK, PAPER, RED), (PAPER, INK, RED), (PAPER, RED, INK)][i]
        mark(s, x+28, 78, 64, ink, hole, dot)
    s.text(420, 226, "Stem. Arc. Seed.", 36, "serif")
    s.text(420, 260, "IDENTITY SYSTEM / 100 × 100", 17, "mono", STONE)
    s.save("assets/identity/monogram.svg")

def art(s, i):
    cx, cy = 280, 190
    if i == 0:  # linkage drawing
        for r in (70, 115, 160): s.circle(cx-60, cy+40, r, c=STONE, extra='stroke-dasharray="3 6"')
        pts = [(cx-60, cy+40), (cx+10, cy-85), (cx+160, cy-40), (cx+205, cy+70)]
        for a, b in zip(pts, pts[1:]): s.line(*a, *b, INK, 18, 'stroke-linecap="round"')
        for x, y in pts: s.circle(x, y, 17, PAPER, INK, 5); s.circle(x, y, 4, RED, "none")
    elif i == 1:  # recursive partition
        x, y, w, h = 40, 40, 480, 300
        for n in range(8):
            fill = [INK, PAPER, STONE, RED, PAPER, INK, PAPER, INK][n]
            if n % 2 == 0:
                cw = w*.618; s.rect(x, y, cw, h, fill, f'stroke="{INK}"'); x += cw; w -= cw
            else:
                ch = h*.618; s.rect(x, y, w, ch, fill, f'stroke="{INK}"'); y += ch; h -= ch
    elif i == 2:  # wave interference
        for ox in (cx-75, cx+75):
            for r in range(10, 150, 12): s.circle(ox, cy, r, sw=1.2)
        s.circle(cx, cy, 34, RED, "none")
    elif i == 4:  # monthly PM2.5 rose, January at the top
        vals = C["projects"][4]["monthly_pm25"]; top = max(vals)
        for r in (60, 105, 150): s.circle(cx, cy, r, c=STONE, extra='stroke-dasharray="3 6"')
        for n, v in enumerate(vals):
            if not v: continue
            r = 30 + 130*v/top; a, b = math.radians(n*30-104), math.radians(n*30-76)
            s.path(f"M{cx} {cy}L{cx+r*math.cos(a):.1f} {cy+r*math.sin(a):.1f}A{r:.1f} {r:.1f} 0 0 1 {cx+r*math.cos(b):.1f} {cy+r*math.sin(b):.1f}Z", RED if v == top else INK, PAPER, 2)
        s.circle(cx, cy, 14, PAPER, "none")
    elif i == 5:  # focus timer dial
        for n in range(60):
            a = math.radians(n*6-90); r = 128 if n % 5 == 0 else 142
            s.line(cx+r*math.cos(a), cy+r*math.sin(a), cx+156*math.cos(a), cy+156*math.sin(a), INK, 4 if n % 5 == 0 else 1.5)
        s.path(f"M{cx} {cy}V{cy-108}A108 108 0 0 1 {cx+108*math.sin(math.radians(150)):.1f} {cy-108*math.cos(math.radians(150)):.1f}Z", RED, "none")
        s.circle(cx, cy, 108, c=INK, sw=2); s.circle(cx, cy, 12, INK, "none")
    else:  # truchet field
        random.seed(7)
        for gx in range(8):
            for gy in range(5):
                x, y, a = 40+gx*60, 40+gy*60, random.choice([0, 90, 180, 270])
                s.add(f'<path transform="rotate({a} {x+30} {y+30})" d="M{x} {y}H{x+60}A60 60 0 0 1 {x} {y+60}Z" fill="{RED if (gx,gy)==(4,2) else INK}"/>')

def projects():
    for i, p in enumerate(C["projects"]):
        s = SVG(380, f'Project {i+1}: {p["name"]}, {p["category"]}')
        left = i % 2 == 0
        s.add(f'<g transform="translate({0 if left else 280} 0)">'); art(s, i); s.add("</g>")
        tx = 578 if left else 32
        s.text(tx, 96, f"{i+1:02}", 74, "serif", RED)
        s.text(tx, 210, p["name"], 36, "black", fit=230)
        s.line(tx, 232, tx+230, 232)
        s.text(tx, 268, p["category"], 19, "mono", fit=230)
        s.text(tx, 306, p["description"], 22, "serif", fit=230)
        s.text(tx, 346, "VIEW REPOSITORY" if p["url"] else "LINK PENDING", 16, "mono", STONE)
        s.save(f"assets/projects/project-{i+1:02}.svg")

def skills():
    s = SVG(640, "Skill map: " + "; ".join(f'{k}: {", ".join(v)}' for k, v in C["skills"].items()))
    header(s, "02", "CONSTELLATION", "星図")
    spots = [(70, 180), (540, 160), (500, 470), (80, 450), (320, 310)]
    hub = (410, 390)
    for (k, v), (x, y) in zip(C["skills"].items(), spots):
        s.line(x+4, y-7, *hub, STONE)
    s.circle(*hub, 54, c=STONE, extra='stroke-dasharray="2 5"')
    for i, ((k, v), (x, y)) in enumerate(zip(C["skills"].items(), spots)):
        s.rect(x-10, y-28, max([s.measure(f"{i+1:02}  {k}",17,"mono")]+[s.measure(t,34,"black") for t in v])+40, 38+len(v)*40, PAPER)
        s.circle(x, y-7, 5, RED, "none")
        s.text(x+18, y, f"{i+1:02}  {k}", 17, "mono", fit=240)
        for j, t in enumerate(v):
            s.text(x+18, y+42+j*40, t, 34, "black", fit=235)
    s.save("assets/graphics/skill-map.svg")

def mascot():
    rows = ["......r.......", "......k.......", "..kkkkkkkkkk..", "..kppppppppk..", "..kpkkppkkpk..",
            "..kpkkppkkpk..", "..kppppppppk..", "..kkkkkkkkkk..", "....kkrrkk....", "..k.kkkkkk.k..", "....k....k....", "...kk....kk..."]
    s = SVG(150, "Pixel robot mascot")
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".": s.rect(48+x*9, 20+y*9, 9, 9, {"k": INK, "r": RED, "p": PAPER}[c], 'shape-rendering="crispEdges"')
    s.add(f'<g fill="{PAPER}" opacity="0"><rect x="84" y="56" width="18" height="18"/><rect x="120" y="56" width="18" height="18"/><animate attributeName="opacity" values="0;1;0" keyTimes="0;.94;.98" calcMode="discrete" dur="5s" repeatCount="indefinite"/></g>')
    s.text(222, 66, "UNIT D-01", 26, "black")
    s.text(222, 100, "Latest: " + C["current_interest"], 24, "serif", fit=560)
    s.text(808, 132, "よろしく", 20, "jp", STONE, anchor="end")
    s.save("assets/graphics/mascot.svg")

def footer():
    s = SVG(420, "End of publication", INK)
    for i in range(1, 22):
        s.path(f"M{420-i*19} 300A{i*19} {i*11} 0 0 1 {420+i*19} 300", c=STONE, sw=.8)
    s.path("M340 300A80 80 0 0 1 500 300Z", RED, "none")
    s.rect(0, 300, 840, 120, INK); s.line(32, 300, 808, 300, PAPER)
    mark(s, 32, 328, 56, PAPER, INK)
    s.text(116, 352, "Keep building.", 30, "serif", PAPER)
    s.text(116, 382, f'{C["name"]} / {C["issue"]} / {C["year"]}', 16, "mono", STONE)
    s.text(808, 374, "奥付", 30, "jp", PAPER, anchor="end")
    s.save("assets/graphics/footer-art.svg")

def divider():
    s = SVG(34, "Divider")
    s.line(32, 17, 808, 17, STONE)
    for i in range(33): s.line(32+i*8, 11, 32+i*8, 23 if i % 8 == 0 else 19, INK)
    s.rect(404, 13, 32, 8, RED); s.register(790, 17)
    s.save("assets/graphics/dividers.svg")

def gif():
    k, w, h, N = 2, 840, 320, 60
    frames = []
    for f in range(N):
        im = Image.new("RGB", (w*k, h*k), PAPER); d = ImageDraw.Draw(im); ph = 2*math.pi*f/N
        d.ellipse([(420-52)*k, (160-52)*k, (420+52)*k, (160+52)*k], fill=RED)
        for j in range(14):
            tilt = j*math.pi/14
            a, b = 330, 25+105*abs(math.sin(ph/2+j*math.pi/14))
            pts = []
            for i in range(121):
                t = 2*math.pi*i/120
                x, y = a*math.cos(t), b*math.sin(t)
                c, sn = math.cos(tilt*.22-.33), math.sin(tilt*.22-.33)
                pts.append(((420+x*c-y*sn)*k, (160+x*sn+y*c)*k))
            d.line(pts, fill=INK, width=k)
        frames.append(im.resize((w, h), Image.LANCZOS))
    pal = Image.new("P", (1, 1))
    rgb = lambda h: [int(h[i:i+2], 16) for i in (1, 3, 5)]
    a, ink, red = rgb(PAPER), rgb(INK), rgb(RED)
    cols = [a, ink, red] + [[round(p+(q-p)*t) for p, q in zip(a, c)] for c in (ink, red) for t in (.25, .5, .75)]
    pal.putpalette(sum(cols, []) + a*(256-len(cols)))
    out = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in frames]
    out[0].save(ROOT/"assets/animation/generative-animation.gif", save_all=True, append_images=out[1:], duration=130, loop=0, optimize=True)

def readme():
    img = lambda p, a: f'<img src="./{p}" width="100%" alt="{a}">'
    link = lambda u, x: f'<a href="{u}">{x}</a>' if u else x
    div = img("assets/graphics/dividers.svg", "")
    def about(p):
        note = f'\n\n*{p["note"]}*' if p["note"] else ""
        return f'### {p["title"]}\n\n{p["what"]}\n\n**Uses:** {p["tech"]} · [View repository]({p["url"]}){note}'
    o = ["<!-- Generated by scripts/build.py. Edit config/profile.json, not this file. -->",
         img("assets/hero/hero-art.svg", f'{C["name"]}. {C["identity"].title()}.'),
         "## Hi, I'm Dheirya", C["intro"],
         img("assets/hero/generative-art.svg", "Generative line study"),
         img("assets/identity/monogram.svg", "D monogram identity system"),
         f'<p align="center"><sub>{" · ".join(C["interests"])}</sub></p>', div, "## Projects"]
    for i, p in enumerate(C["projects"]):
        o += [link(p["url"], img(f"assets/projects/project-{i+1:02}.svg", f'{p["title"]} illustration')), about(p)]
    o += [div, "## Skills", "Technologies that appear in the projects above. This is not a proficiency rating, and team projects include shared work.",
          img("assets/graphics/skill-map.svg", "; ".join(f'{k}: {", ".join(v)}' for k, v in C["skills"].items())),
          "## GitHub activity", "**Contribution heatmap:** one square per day over the last year. Darker red means more contributions.",
          img("assets/data/activity.svg", "Contribution activity and heatmap"),
          "**Numbers:** public repositories, stars, day streaks and most-used languages.",
          img("assets/data/stats.svg", "GitHub statistics, streaks and languages"),
          img("assets/animation/generative-animation.gif", "Slowly turning orbital lines"),
          img("assets/graphics/mascot.svg", f'Pixel robot. Latest: {C["current_interest"]}'), div,
          img("assets/graphics/footer-art.svg", "Keep building."),
          "```text\n   +------------------------------+\n   |  |) HEIRYA        END / 完   |\n   |  o----o----o----[ ]          |\n   +------------------------------+\n```"]
    links = [f"[{n}]({u})" for n, u in C["social"].items() if u]
    if C["email"]: links.append(f'[Email](mailto:{C["email"]})')
    o.append("**Find me:** " + " · ".join(links))
    (ROOT/"README.md").write_text("\n\n".join(o)+"\n")

for fn in (hero, generative, monogram, projects, skills, mascot, footer, divider, gif, readme): fn()
