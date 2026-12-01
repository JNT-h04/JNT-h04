"""Draws the animated arcade SVGs used by the profile README.

    python scripts/build.py

Everything is generated here rather than hand-edited, so the pixel font, the
palette and the numbers stay consistent across every image. No external
fonts or images: an SVG shown on GitHub cannot load them, so the lettering is
drawn from a 5x7 pixel font defined below.
"""

import json
import random
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

# Palette: an arcade cabinet at night.
BG0, BG1 = "#0b0820", "#1c0f3f"
CYAN, PINK, YELLOW, GREEN, ORANGE, VIOLET = "#3df2ff", "#ff3d7f", "#ffd23f", "#5cff8d", "#ff9f43", "#a78bfa"
DIM, TEXT = "#6f6a8f", "#e8e6ff"

# ---------------------------------------------------------------- pixel font
# 5 columns x 7 rows, '#' = lit.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "%": ["##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "#": [".#.#.", "#####", ".#.#.", ".#.#.", ".#.#.", "#####", ".#.#."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
    "~": [".....", ".....", ".#...", "#.#.#", "...#.", ".....", "....."],
    # custom: a heart, a play triangle and a middle dot
    "♥": [".....", ".#.#.", "#####", "#####", ".###.", "..#..", "....."],
    "►": ["#....", "##...", "###..", "####.", "###..", "##...", "#...."],
    "·": [".....", ".....", ".....", "..#..", ".....", ".....", "....."],
}
ADV = 6  # 5 columns + 1 of spacing


def text_width(s: str, px: float) -> float:
    return (len(s) * ADV - 1) * px


def pixel_text(s: str, x: float, y: float, px: float, fill: str, cls: str = "", extra: str = "") -> str:
    """Draw `s` with its top-left at (x, y); each font pixel is `px` wide."""
    rects = []
    for i, ch in enumerate(s.upper()):
        rows = GLYPHS.get(ch, GLYPHS["?"])
        ox = x + i * ADV * px
        for r, row in enumerate(rows):
            c = 0
            while c < 5:  # merge runs of lit pixels into one rect
                if row[c] == "#":
                    start = c
                    while c < 5 and row[c] == "#":
                        c += 1
                    rects.append(
                        f'<rect x="{ox + start * px:.2f}" y="{y + r * px:.2f}" width="{(c - start) * px:.2f}" height="{px:.2f}"/>'
                    )
                else:
                    c += 1
    attrs = f' class="{cls}"' if cls else ""
    return f'<g fill="{fill}"{attrs}{extra}>{"".join(rects)}</g>'


def centred(s: str, cx: float, y: float, px: float, fill: str, cls: str = "", extra: str = "") -> str:
    return pixel_text(s, cx - text_width(s, px) / 2, y, px, fill, cls, extra)


def sprite(rows: list[str], x: float, y: float, px: float, colours: dict[str, str]) -> str:
    out = []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in colours:
                out.append(f'<rect x="{x + c * px}" y="{y + r * px}" width="{px}" height="{px}" fill="{colours[ch]}"/>')
    return "".join(out)


def frame(w: int, h: int, body: str, style: str, border: str = CYAN) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset="1" stop-color="{BG1}"/></linearGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity="0.22"/></pattern>
</defs>
<style>
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  .blink {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  {style}
</style>
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="14" fill="url(#bg)" stroke="{border}" stroke-width="3"/>
{body}
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="14" fill="url(#scan)" pointer-events="none"/>
</svg>
"""


# ---------------------------------------------------------------- title screen
HERO_A = [  # running, frame A
    "..kkkk..",
    ".kssssk.",
    ".ksesek.",
    "..ssss..",
    ".ccccccc",
    "c.cccc..",
    "..bbbb..",
    ".b....b.",
]
HERO_B = [  # running, frame B
    "..kkkk..",
    ".kssssk.",
    ".ksesek.",
    "..ssss..",
    "ccccccc.",
    "..cccc.c",
    "..bbbb..",
    "..b..b..",
]
BUG = [
    "g......g",
    ".g....g.",
    "..gggg..",
    ".gwggwg.",
    "gggggggg",
    ".gggggg.",
    "g.g..g.g",
    "........",
]


def title_svg() -> str:
    W, H = 900, 410
    rnd = random.Random(7)  # fixed seed: the sky never rearranges itself
    stars = []
    for _ in range(90):
        x, y = rnd.randint(10, W - 10), rnd.randint(10, 330)
        s = rnd.choice([2, 2, 2, 3])
        d = rnd.uniform(0, 4)
        colour = rnd.choice([TEXT, TEXT, CYAN, VIOLET])
        stars.append(f'<rect class="tw" x="{x}" y="{y}" width="{s}" height="{s}" fill="{colour}" style="animation-delay:-{d:.2f}s"/>')

    # a blocky skyline behind the runner
    towers, x = [], 0
    while x < W:
        w, h = rnd.randint(34, 70), rnd.randint(30, 78)
        towers.append(f'<rect x="{x}" y="{350 - h}" width="{w}" height="{h}" fill="#150b33"/>')
        for wy in range(350 - h + 10, 342, 14):
            for wx in range(x + 8, x + w - 8, 12):
                if rnd.random() < 0.28:
                    c = rnd.choice([YELLOW, PINK, CYAN])
                    towers.append(f'<rect class="win" x="{wx}" y="{wy}" width="4" height="5" fill="{c}" style="animation-delay:-{rnd.uniform(0, 6):.1f}s"/>')
        x += w + rnd.randint(0, 6)

    name = "JANIT B"
    px = 11
    title_y = 64
    hero_colours = {"k": "#2b1a12", "s": "#f1c27d", "e": "#101010", "c": CYAN, "b": "#3b3b8f"}
    hero_x, ground = 170, 350
    tagline = "> FROM RAW DATA TO WORKING ML SYSTEMS_"
    tag_px = 2
    tag_w = text_width(tagline, tag_px)
    # one width per typed character, then hold the full line for a while
    chars = len(tagline)
    typing_steps = ";".join(str(round(i * ADV * tag_px, 1)) for i in range(chars + 1)) + ";" + ";".join([str(round(tag_w + 4, 1))] * 22)

    style = f"""
  .tw {{ animation: tw 3.2s ease-in-out infinite; }}
  @keyframes tw {{ 0%,100% {{ opacity: .25; }} 50% {{ opacity: 1; }} }}
  .win {{ animation: win 6s steps(1) infinite; }}
  @keyframes win {{ 0%,70% {{ opacity: .9; }} 71%,100% {{ opacity: .15; }} }}
  .title {{ animation: glitch 5s steps(1) infinite; }}
  @keyframes glitch {{ 0%,92%,100% {{ transform: translate(0,0); }} 93% {{ transform: translate(-4px,0); }} 95% {{ transform: translate(3px,-2px); }} 97% {{ transform: translate(-1px,1px); }} }}
  .shadow {{ animation: shadow 5s steps(1) infinite; }}
  @keyframes shadow {{ 0%,92%,100% {{ transform: translate(5px,5px); }} 93% {{ transform: translate(10px,3px); }} 95% {{ transform: translate(0,7px); }} }}
  .floor {{ animation: floor .6s linear infinite; }}
  @keyframes floor {{ to {{ transform: translateX(-40px); }} }}
  .fa {{ animation: fa .3s steps(1) infinite; }}
  .fb {{ animation: fb .3s steps(1) infinite; }}
  @keyframes fa {{ 50% {{ opacity: 0; }} }}
  @keyframes fb {{ 0% {{ opacity: 0; }} 50% {{ opacity: 1; }} }}
  .hero {{ animation: jump 4s infinite; }}
  @keyframes jump {{ 0%,72%,90%,100% {{ transform: translateY(0); animation-timing-function: ease-out; }} 81% {{ transform: translateY(-44px); animation-timing-function: ease-in; }} }}
  .bug {{ animation: bug 4s linear infinite; }}
  @keyframes bug {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{W + 60}px); }} }}
  .pts {{ animation: pts 4s infinite; opacity: 0; }}
  @keyframes pts {{ 0%,82% {{ opacity: 0; transform: translateY(0); }} 86% {{ opacity: 1; }} 98% {{ opacity: 0; transform: translateY(-26px); }} 100% {{ opacity: 0; }} }}
"""
    hud = (
        pixel_text("P1 JANIT_B", 24, 22, 2.4, CYAN)
        + centred("HI-SCORE 99.0", W / 2, 22, 2.4, YELLOW)
        + pixel_text("LIVES ♥♥♥", W - 24 - text_width("LIVES ♥♥♥", 2.4), 22, 2.4, PINK)
    )
    body = f"""
{''.join(stars)}
{''.join(towers)}
{hud}
{centred(name, W / 2, title_y, px, PINK, 'shadow', ' opacity="0.85"')}
{centred(name, W / 2, title_y, px, CYAN, 'title')}
{centred("AI / ML ENGINEER", W / 2, title_y + 7 * px + 20, 3.5, YELLOW)}
<clipPath id="typed"><rect x="{(W - tag_w) / 2}" y="{title_y + 7 * px + 58}" height="18" width="0">
  <animate attributeName="width" dur="6s" repeatCount="indefinite" calcMode="discrete" values="{typing_steps}"/></rect></clipPath>
<g clip-path="url(#typed)">{pixel_text(tagline, (W - tag_w) / 2, title_y + 7 * px + 60, tag_px, TEXT)}</g>
{centred("PRESS START", W / 2, 252, 3, GREEN, 'blink')}
<rect x="2" y="{ground}" width="{W - 4}" height="{H - ground - 16}" fill="#120a2c"/>
<g class="floor">{''.join(f'<rect x="{x}" y="{ground + 8}" width="20" height="4" fill="{VIOLET}" opacity="0.6"/>' for x in range(0, W + 80, 40))}</g>
<rect x="2" y="{ground}" width="{W - 4}" height="3" fill="{PINK}"/>
<g class="bug" style="transform-box: view-box"><g transform="translate({W + 10} {ground - 28})">{sprite(BUG, 0, 0, 3.5, {"g": GREEN, "w": "#ffffff"})}</g></g>
<g class="hero">
  <g class="fa">{sprite(HERO_A, hero_x, ground - 36, 4.5, hero_colours)}</g>
  <g class="fb">{sprite(HERO_B, hero_x, ground - 36, 4.5, hero_colours)}</g>
</g>
<g class="pts">{pixel_text("+100 BUG DODGED", hero_x + 50, ground - 70, 2, YELLOW)}</g>
{pixel_text("CREDIT 01", 24, H - 40, 2, DIM)}
{pixel_text("(C) 2026 JNT-H04", W - 24 - text_width("(C) 2026 JNT-H04", 2), H - 40, 2, DIM)}
"""
    return frame(W, H, body, style, CYAN)


# ---------------------------------------------------------------- section banners
def banner_svg(label: str, colour: str) -> str:
    W, H = 900, 64
    tw = text_width(label, 4)
    style = """
  .spark { animation: spark 2.4s ease-in-out infinite; }
  @keyframes spark { 0%,100% { opacity: .2; } 50% { opacity: 1; } }
  .run { animation: run 3s linear infinite; }
  @keyframes run { from { transform: translateX(0); } to { transform: translateX(28px); } }
"""
    dashes_l = "".join(f'<rect x="{x}" y="30" width="12" height="4" fill="{colour}" opacity="0.5"/>' for x in range(-28, int(W / 2 - tw / 2 - 40), 28))
    dashes_r = "".join(f'<rect x="{x}" y="30" width="12" height="4" fill="{colour}" opacity="0.5"/>' for x in range(int(W / 2 + tw / 2 + 40), W + 28, 28))
    body = f"""
<clipPath id="c"><rect x="6" y="6" width="{W - 12}" height="{H - 12}" rx="10"/></clipPath>
<g clip-path="url(#c)"><g class="run">{dashes_l}</g><g class="run">{dashes_r}</g></g>
{pixel_text("►", W / 2 - tw / 2 - 30, 18, 4, colour, "blink")}
{centred(label, W / 2, 18, 4, colour)}
<g class="spark">{pixel_text("*", W / 2 + tw / 2 + 14, 18, 4, YELLOW)}</g>
"""
    return frame(W, H, body, style, colour)


# ---------------------------------------------------------------- quest cards
# Each card links to the project's own repository, so the text describes what
# that repository contains.
QUESTS = [
    dict(n="01", code="ECHO", title="Meeting Assistant", colour=PINK,
         lines=["Meeting recording in: who said what, the", "decisions and action items, each linked", "to the moment it was said. Open models."],
         loot="SCORE: 99.0% vs Gemini 81.6%"),
    dict(n="02", code="SENTINEL", title="Fraud Detection", colour=VIOLET,
         lines=["Flags card fraud in 284,807 real", "transactions with XGBoost and LightGBM,", "tested on a later time period."],
         loot="SCORE: PR-AUC 0.798 · 90% precision"),
    dict(n="03", code="FORESIGHT", title="Pharma Sales Forecasting", colour=GREEN,
         lines=["Forecasts a pharmacy's weekly sales of", "8 drug groups a month ahead, comparing", "6 models on a held-out year, no leakage."],
         loot="LOOT: XGBoost · Prophet · ETS · pytest"),
    dict(n="04", code="FRACTURE", title="Crack Severity", colour=ORANGE,
         lines=["Photo of a concrete crack in: severity", "from a fine-tuned ResNet50, plus age,", "angle and likely cause from classic CV."],
         loot="SCORE: 96.9% val · 30,015 images"),
    dict(n="05", code="LEXICON", title="Book Summarizer", colour=CYAN,
         lines=["Upload a PDF book. It is split into", "chapters, and each one gets a summary,", "key insights and flashcards."],
         loot="LOOT: Gemini · PyMuPDF · Streamlit"),
]


def quest_svg(q: dict) -> str:
    W, H = 440, 240
    c = q["colour"]
    status_colour = GREEN
    status = "SOURCE"
    style = f"""
  .glow {{ animation: glow 2.6s ease-in-out infinite; }}
  @keyframes glow {{ 0%,100% {{ opacity: .35; }} 50% {{ opacity: .9; }} }}
  .cta {{ animation: cta 1.4s steps(2) infinite; }}
  @keyframes cta {{ 50% {{ transform: translateX(4px); }} }}
  text {{ font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, 'Courier New', monospace; }}
"""
    body_lines = "".join(
        f'<text x="24" y="{128 + i * 20}" font-size="13.5" fill="{TEXT}">{escape(line)}</text>' for i, line in enumerate(q["lines"])
    )
    status_px = 2
    status_txt = status.replace("●", "").strip()
    status_w = text_width(status_txt, status_px) + 20
    body = f"""
<rect class="glow" x="10" y="10" width="{W - 20}" height="{H - 20}" rx="10" fill="none" stroke="{c}" stroke-width="2"/>
{pixel_text(f"QUEST {q['n']}", 24, 26, 2, DIM)}
<rect x="{W - 24 - status_w}" y="20" width="{status_w}" height="24" rx="4" fill="none" stroke="{status_colour}" stroke-width="2"/>
{pixel_text(status_txt, W - 24 - status_w + 10, 26, status_px, status_colour)}
{pixel_text(q["code"], 24, 52, 4, c)}
<text x="24" y="102" font-size="13.5" fill="{DIM}">{escape(q["title"])}</text>
{body_lines}
<rect x="24" y="190" width="{W - 48}" height="2" fill="{c}" opacity="0.4"/>
<text x="24" y="216" font-size="12.5" fill="{YELLOW}">{escape(q["loot"])}</text>
<g class="cta">{pixel_text("CODE ►", W - 24 - text_width("CODE ►", 2), 206, 2, c)}</g>
"""
    return frame(W, H, body, style, c)


# ---------------------------------------------------------------- character sheet
def character_svg() -> str:
    W, H = 900, 400
    rows = [
        ("NAME", "Janit B"),
        ("CLASS", "AI/ML Engineer"),
        ("GUILD", "VIT Chennai · CSE (AI & ML)"),
        ("LEVEL", "Final year · class of 2027"),
        ("CGPA", "8.24 / 10"),
        ("XP", "AI & Software Intern, Strategy Fox"),
        ("SPAWN", "Salem, Tamil Nadu, India"),
    ]
    achievements = [
        ("BEAT GEMINI", "Speaker accuracy 99.0% vs Gemini's 81.6%", PINK),
        ("BUG SQUASHER", "Word-level alignment took 90.2% to 99.0%", CYAN),
        ("LEAK HUNTER", "Time split: PR-AUC 0.798, not a leaky 0.877", ORANGE),
        ("NO FAKE NAMES", "0 wrong speaker names: every claim checked", GREEN),
        ("REAL CUSTOMERS", "AI voice agent live for e-commerce clients", YELLOW),
        ("TEST GRINDER", "pytest suites and CI on GitHub Actions", VIOLET),
    ]
    style = f"""
  text {{ font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, 'Courier New', monospace; }}
  /* Always visible: browsers pause animations in off-screen images, so a
     one-shot fade-in could leave the list blank. Only a shine sweeps it. */
  .ach {{ animation: shine 6s ease-in-out infinite; }}
  @keyframes shine {{ 0%,86%,100% {{ opacity: 1; }} 91% {{ opacity: .55; }} }}
  .cup {{ animation: cup 3s ease-in-out infinite; }}
  @keyframes cup {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: .45; }} }}
  .cursor {{ animation: blink 1s steps(1) infinite; }}
"""
    left = [pixel_text("CHARACTER", 36, 34, 3, CYAN)]
    for i, (k, v) in enumerate(rows):
        y = 92 + i * 38
        left.append(pixel_text(k, 36, y - 11, 2, DIM))
        left.append(f'<text x="130" y="{y}" font-size="15" fill="{TEXT}">{escape(v)}</text>')
        left.append(f'<rect x="36" y="{y + 12}" width="360" height="1" fill="{DIM}" opacity="0.35"/>')
    trophy = [".yyyyy.", "yyyyyyy", "y.yyy.y", ".yyyyy.", "..yyy..", "...y...", ".yyyyy."]
    right = [pixel_text(f"ACHIEVEMENTS {len(achievements)}/{len(achievements)}", 450, 34, 3, YELLOW)]
    for i, (name, desc, colour) in enumerate(achievements):
        y = 80 + i * 50
        right.append(
            f'<g class="ach" style="animation-delay:{0.4 + i * 0.35:.2f}s">'
            f'<g class="cup" style="animation-delay:-{i * 0.5}s">{sprite(trophy, 450, y, 4, {"y": colour})}</g>'
            f'{pixel_text(name, 492, y + 1, 2.2, colour)}'
            f'<text x="492" y="{y + 32}" font-size="12.5" fill="{TEXT}">{escape(desc)}</text></g>'
        )
    body = f"""
<rect x="420" y="30" width="2" height="{H - 60}" fill="{DIM}" opacity="0.4"/>
{''.join(left)}
{''.join(right)}
{pixel_text("> _", 36, H - 36, 2, GREEN, "cursor")}
"""
    return frame(W, H, body, style, YELLOW)


# ---------------------------------------------------------------- continue screen
def continue_svg() -> str:
    W, H = 900, 200
    digits = "".join(
        f'<g class="d" style="animation-delay:{i}s">{centred(str(9 - i), W / 2 + 150, 46, 6, PINK)}</g>' for i in range(10)
    )
    style = """
  .d { opacity: 0; animation: d 10s steps(1) infinite; }
  @keyframes d { 0% { opacity: 1; } 10%,100% { opacity: 0; } }
  .coin { animation: coin 1.2s ease-in-out infinite; }
  @keyframes coin { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
"""
    coin = [".yyy.", "yyyyy", "yy.yy", "yy.yy", "yy.yy", "yyyyy", ".yyy."]
    cta = "INSERT COIN ► SEND ME AN EMAIL"
    body = f"""
{centred("CONTINUE?", W / 2 - 60, 46, 6, CYAN)}
{digits}
<g class="coin">{sprite(coin, W / 2 + 20 - text_width(cta, 3) / 2 - 50, 126, 5, {"y": YELLOW})}</g>
{centred(cta, W / 2 + 20, 132, 3, YELLOW, "blink")}
"""
    return frame(W, H, body, style, PINK)


# ---------------------------------------------------------------- practice arena
LEETCODE_USER = "janit2006"
CACHE = Path(__file__).resolve().parent / "leetcode.json"


def leetcode_stats() -> dict:
    """Solved counts straight from LeetCode, cached so a build works offline.

    Rank is deliberately not shown: it mostly tracks the total count, and the
    difficulty mix says more about the solving.
    """
    query = '{matchedUser(username:"%s"){submitStatsGlobal{acSubmissionNum{difficulty count}}}}' % LEETCODE_USER
    req = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=json.dumps({"query": query}).encode(),
        # LeetCode refuses urllib's default User-Agent with a 403.
        headers={"Content-Type": "application/json", "Referer": "https://leetcode.com", "User-Agent": "Mozilla/5.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            rows = json.load(res)["data"]["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]
        stats = {r["difficulty"].lower(): r["count"] for r in rows}
        stats["as_of"] = date.today().strftime("%d %b %Y").upper()
        CACHE.write_text(json.dumps(stats, indent=1))
    except Exception as exc:  # offline: keep the last numbers we saw
        print(f"leetcode unreachable ({exc}); using {CACHE.name}")
        stats = json.loads(CACHE.read_text())
    return stats


def arena_svg() -> str:
    W, H = 900, 250
    st = leetcode_stats()
    easy, medium, hard, total = st["easy"], st["medium"], st["hard"], st["all"]
    tough = round(100 * (medium + hard) / total) if total else 0
    top = max(easy, medium, hard, 1)
    bar_x, bar_w = 290, 270
    style = """
  .sweep { animation: sweep 3.5s ease-in-out infinite; }
  @keyframes sweep { 0% { transform: translateX(-60px); opacity: 0; } 20% { opacity: .55; } 60%,100% { transform: translateX(360px); opacity: 0; } }
  .big { animation: pulse 2.2s ease-in-out infinite; }
  @keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: .75; } }
"""
    bars = []
    for i, (label, n, colour) in enumerate([("EASY", easy, GREEN), ("MEDIUM", medium, YELLOW), ("HARD", hard, PINK)]):
        y = 62 + i * 46
        w = max(8, bar_w * n / top)
        bars.append(pixel_text(label, 196, y + 4, 2.4, colour))
        bars.append(f'<rect x="{bar_x}" y="{y}" width="{bar_w}" height="24" fill="none" stroke="{DIM}" stroke-width="2" opacity="0.5"/>')
        # blocky segments, like a health bar
        seg = 12
        for sx in range(0, int(w) - 4, seg):
            bars.append(f'<rect x="{bar_x + 4 + sx}" y="{y + 4}" width="{min(seg - 3, w - 8 - sx)}" height="16" fill="{colour}"/>')
        bars.append(f'<clipPath id="b{i}"><rect x="{bar_x}" y="{y}" width="{w}" height="24"/></clipPath>')
        bars.append(f'<g clip-path="url(#b{i})"><rect class="sweep" style="animation-delay:{i * 0.4}s" x="{bar_x}" y="{y}" width="40" height="24" fill="#fff"/></g>')
        bars.append(pixel_text(str(n), bar_x + bar_w + 18, y + 4, 2.4, colour))
    body = f"""
{pixel_text("LEETCODE", 36, 30, 2.4, DIM)}
<g class="big">{pixel_text(str(total), 36, 70, 9, CYAN)}</g>
{pixel_text("SOLVED", 36, 146, 3, CYAN)}
{''.join(bars)}
{pixel_text("BOSS KILLS: " + str(hard), 680, 70, 2, PINK)}
{pixel_text(str(tough) + "% MED+HARD", 680, 100, 2, YELLOW)}
{pixel_text(str(medium) + " MEDIUMS", 680, 130, 2, GREEN)}
<rect x="36" y="{H - 58}" width="{W - 72}" height="1" fill="{DIM}" opacity="0.4"/>
{pixel_text("UPDATED " + st["as_of"], 36, H - 42, 2, DIM)}
{pixel_text("VIEW PROFILE ►", W - 36 - text_width("VIEW PROFILE ►", 2), H - 42, 2, VIOLET, "blink")}
"""
    return frame(W, H, body, style, VIOLET)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = {
        "title.svg": title_svg(),
        "banner-quests.svg": banner_svg("QUEST LOG", ORANGE),
        "banner-player.svg": banner_svg("PLAYER STATS", YELLOW),
        "banner-inventory.svg": banner_svg("INVENTORY", GREEN),
        "banner-arena.svg": banner_svg("PRACTICE ARENA", VIOLET),
        "banner-guild.svg": banner_svg("JOIN MY PARTY", PINK),
        "character.svg": character_svg(),
        "continue.svg": continue_svg(),
        "arena.svg": arena_svg(),
    }
    for q in QUESTS:
        files[f"quest-{q['code'].lower()}.svg"] = quest_svg(q)
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
