"""Draws the SVGs used by the profile README.

    python scripts/build.py

Every image comes in a dark and a light version (README.md picks one with
<picture> and prefers-color-scheme), so the page suits both GitHub themes.

Rules for these SVGs, learnt the hard way:
- An SVG shown through <img> cannot load fonts or images, so text uses the
  system font stacks below.
- Nothing may depend on an animation to become visible: browsers pause
  animations in off-screen images. Every element is drawn in its final state
  and the animations only add motion on top.
"""

import json
import random
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
CACHE = Path(__file__).resolve().parent / "leetcode.json"
LEETCODE_USER = "janit2006"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# GitHub's own greys, plus one gradient accent.
THEMES = {
    "dark": dict(text="#e6edf3", muted="#8d96a0", faint="#30363d", card="#161b22",
                 a="#a78bfa", b="#22d3ee", head="#ffffff", easy="#22d3ee", medium="#a78bfa", hard="#f472b6"),
    "light": dict(text="#1f2328", muted="#59636e", faint="#d1d9e0", card="#f6f8fa",
                  a="#7c3aed", b="#0891b2", head="#67e8f9", easy="#0891b2", medium="#7c3aed", hard="#db2777"),
}

BASE_STYLE = f"""
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""


def svg(w: int, h: int, body: str, style: str, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}">\n<style>{BASE_STYLE}{style}</style>\n{body}\n</svg>\n'
    )


def gradient(gid: str, t: dict, x1: float, x2: float) -> str:
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0">'
        f'<stop offset="0" stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient>'
    )


# ---------------------------------------------------------------- signal grid
# The header and footer are a grid of faint lines that light pulses race along,
# like data on a circuit board. Crossings flicker like activations and a few
# cells glow and fade like an attention map. All of it is decoration: the text
# never depends on an animation.
CELL = 26


def grid_lines(W: int, H: int, t: dict) -> tuple[list[float], list[float], str]:
    xs = [(W - (W // CELL - 1) * CELL) / 2 + k * CELL for k in range(W // CELL)]
    ys = [(H - (H // CELL - 1) * CELL) / 2 + j * CELL for j in range(H // CELL)]
    lines = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/>' for x in xs) + \
        "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in ys)
    return xs, ys, f'<g stroke="{t["faint"]}" stroke-width="1" opacity=".7">{lines}</g>'


def pulses(W: int, H: int, xs: list[float], ys: list[float], n_h: int, n_v: int, rng: random.Random) -> str:
    """Short glowing streaks that run the length of a grid line, some each way."""
    out = []
    for i in range(n_h + n_v):
        horizontal = i < n_h
        dur = rng.uniform(3.2, 6.5)
        delay = -rng.uniform(0, dur)
        flip = rng.random() < 0.4
        if horizontal:
            y = rng.choice(ys)
            mirror = f' transform="translate({W},0) scale(-1,1)"' if flip else ""
            streak = (f'<rect x="-84" y="{y - 1}" width="84" height="2" fill="url(#ph)"/>'
                      f'<circle cx="0" cy="{y}" r="2.6" fill="url(#head)"/>')
            out.append(f'<g{mirror}><g class="run-h" style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s">{streak}</g></g>')
        else:
            x = rng.choice(xs)
            mirror = f' transform="translate(0,{H}) scale(1,-1)"' if flip else ""
            streak = (f'<rect x="{x - 1}" y="-70" width="2" height="70" fill="url(#pv)"/>'
                      f'<circle cx="{x}" cy="0" r="2.6" fill="url(#head)"/>')
            out.append(f'<g{mirror}><g class="run-v" style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s">{streak}</g></g>')
    return "".join(out)


def grid_defs(t: dict) -> str:
    return f"""
  <linearGradient id="ph" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['a']}" stop-opacity="0"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
  <linearGradient id="pv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['a']}" stop-opacity="0"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
  <radialGradient id="head"><stop offset="0" stop-color="{t['head']}"/><stop offset="1" stop-color="{t['b']}"/></radialGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>"""


GRID_STYLE = """
  .run-h { animation: run-h linear infinite; }
  @keyframes run-h { from { transform: translateX(-20px); } to { transform: translateX(934px); } }
  .run-v { animation: run-v linear infinite; }
  @keyframes run-v { from { transform: translateY(-20px); } to { transform: translateY(350px); } }
  .tw { animation: tw ease-in-out infinite; }
  @keyframes tw { 0%, 100% { opacity: .12; } 50% { opacity: 1; } }
  .cell { animation: cell ease-in-out infinite; }
  @keyframes cell { 0%, 100% { opacity: 0; } 50% { opacity: .17; } }
"""


# ---------------------------------------------------------------- header
def header(t: dict) -> str:
    W, H = 830, 260
    rng = random.Random(7)
    xs, ys, lines = grid_lines(W, H, t)
    cx, cy = W / 2, 136

    def calm(x: float, y: float) -> bool:  # keep the busy bits out from behind the name
        return ((x - cx) / 330) ** 2 + ((y - cy) / 92) ** 2 < 1

    nodes = [(x, y) for x in xs for y in ys if not calm(x, y)]
    twinkles = "".join(
        f'<circle class="tw" cx="{x}" cy="{y}" r="1.8" fill="{t["b"] if rng.random() < .5 else t["a"]}" '
        f'style="animation-duration:{(d := rng.uniform(2.2, 5.5)):.2f}s;animation-delay:{-rng.uniform(0, d):.2f}s"/>'
        for x, y in rng.sample(nodes, 46)
    )
    cells = "".join(
        f'<rect class="cell" x="{x + 1}" y="{y + 1}" width="{CELL - 2}" height="{CELL - 2}" rx="3" fill="{t["a"] if rng.random() < .5 else t["b"]}" '
        f'style="animation-duration:{(d := rng.uniform(3, 7)):.2f}s;animation-delay:{-rng.uniform(0, d):.2f}s"/>'
        for x, y in rng.sample([(x, y) for x, y in nodes if x < W - CELL and y < H - CELL], 16)
    )
    style = GRID_STYLE + """
  .blink { animation: blink 1.1s steps(2, start) infinite; }
  @keyframes blink { to { visibility: hidden; } }
"""
    body = f"""
<defs>
  {gradient("g", t, 280, 560)}{grid_defs(t)}
  <clipPath id="panel"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>
  <radialGradient id="calm" cx="{cx}" cy="{cy}" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate({cx} {cy}) scale(340 100) translate({-cx} {-cy})">
    <stop offset="0" stop-color="{t['card']}"/><stop offset=".55" stop-color="{t['card']}" stop-opacity=".92"/><stop offset="1" stop-color="{t['card']}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{t['card']}"/>
<g clip-path="url(#panel)">
  {lines}{cells}{twinkles}
  <g filter="url(#glow)">{pulses(W, H, xs, ys, 6, 5, rng)}</g>
  <rect x="0" y="0" width="{W}" height="{H}" fill="url(#calm)"/>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{t['faint']}"/>
<text class="mono" x="{cx}" y="84" font-size="12.5" letter-spacing="3" text-anchor="middle" fill="{t['muted']}">AI / ML ENGINEER  ·  VIT CHENNAI  ·  CLASS OF 2027</text>
<text class="sans" x="{cx}" y="152" font-size="70" font-weight="700" letter-spacing="-2" text-anchor="middle" fill="{t['text']}">Janit B<tspan class="blink" fill="url(#g)">_</tspan></text>
<text class="sans" x="{cx}" y="192" font-size="18" text-anchor="middle" fill="{t['muted']}">I build machine learning systems, from raw data to working software.</text>
"""
    return svg(W, H, body, style, "Janit B. AI / ML engineer, VIT Chennai, class of 2027. "
               "I build machine learning systems, from raw data to working software.")


def footer(t: dict) -> str:
    W, H = 830, 30
    rng = random.Random(11)
    body = f"""
<defs>{grid_defs(t)}</defs>
<line x1="0" y1="15" x2="{W}" y2="15" stroke="{t['faint']}"/>
<g filter="url(#glow)">{pulses(W, H, [], [15], 2, 0, rng)}</g>
"""
    return svg(W, H, body, GRID_STYLE, "")


# ---------------------------------------------------------------- project cards
# Each card links to the project's own repository, so the text describes what
# that repository contains. Every number is copied from that repository.
PROJECTS = [
    dict(n="01", code="ECHO", title="Meeting assistant", slug="echo",
         lines=["Who said what, plus decisions and action", "items, each linked to the moment it was said."],
         metric="99.0%", note="of words on the right speaker  ·  Gemini: 81.6%"),
    dict(n="02", code="SENTINEL", title="Fraud detection", slug="sentinel",
         lines=["XGBoost and LightGBM on 284,807 card", "transactions, tested on a later time period."],
         metric="0.798", note="PR-AUC  ·  90% precision on unseen weeks"),
    dict(n="03", code="FORESIGHT", title="Pharma sales forecasting", slug="foresight",
         lines=["8 drug groups, a month ahead. 6 models,", "walk-forward on a held-out year."],
         metric="0.949", note="mean test MASE  ·  XGBoost, best of 6"),
    dict(n="04", code="FRACTURE", title="Crack severity", slug="fracture",
         lines=["Fine-tuned ResNet50, 4 classes, 96.4%", "accuracy on 30,000 images."],
         metric="0.73 → 0.89", note="rare-class recall after I fixed a weighting bug"),
    dict(n="05", code="LEXICON", title="Book summarizer", slug="lexicon",
         lines=["A PDF book in: chapter summaries,", "key insights and flashcards out."],
         metric="PDF → notes", note="Gemini API  ·  PyMuPDF  ·  Streamlit"),
    dict(n="→", code="PORTFOLIO", title="Read the write-ups", slug="more",
         lines=["How each project works, what it scored", "and where it falls short."],
         metric="janit-portfolio", note="jnt-h04.github.io/janit-portfolio"),
]


def card(p: dict, t: dict) -> str:
    W, H = 415, 214
    style = """
  .pulse { animation: pulse 2.4s ease-in-out infinite; }
  @keyframes pulse { 50% { opacity: .25; } }
"""
    lines = "".join(
        f'<text class="sans" x="26" y="{110 + i * 21}" font-size="14.5" fill="{t["muted"]}">{escape(s)}</text>'
        for i, s in enumerate(p["lines"])
    )
    body = f"""
<defs>{gradient("g", t, 26, 300)}</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{t['card']}" stroke="{t['faint']}"/>
<circle class="pulse" cx="30" cy="33" r="4" fill="url(#g)"/>
<text class="mono" x="44" y="38" font-size="12.5" letter-spacing="2" fill="{t['muted']}">{escape(p['n'])}  {escape(p['code'])}</text>
<text class="mono" x="{W - 26}" y="38" font-size="15" text-anchor="end" fill="{t['muted']}">↗</text>
<text class="sans" x="26" y="78" font-size="23" font-weight="600" fill="{t['text']}">{escape(p['title'])}</text>
{lines}
<text class="sans" x="26" y="178" font-size="30" font-weight="700" letter-spacing="-.5" fill="url(#g)">{escape(p['metric'])}</text>
<text class="mono" x="26" y="200" font-size="11.5" fill="{t['muted']}">{escape(p['note'])}</text>
"""
    return svg(W, H, body, style, f"{p['code']}: {p['title']}. {' '.join(p['lines'])} {p['metric']}, {p['note']}.")


# ---------------------------------------------------------------- leetcode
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


def leetcode(t: dict, st: dict) -> str:
    W, H = 830, 118
    easy, medium, hard, total = st["easy"], st["medium"], st["hard"], st["all"]
    x0, x1, gap = 250, 804, 6
    span = x1 - x0 - 2 * gap
    style = """
  .sheen { animation: sheen 5s ease-in-out infinite; }
  @keyframes sheen { from { transform: translateX(-120px); } 60%, to { transform: translateX(830px); } }
"""
    segs, labels, clip = [], [], []
    x = x0
    for name, n in (("easy", easy), ("medium", medium), ("hard", hard)):
        w = span * n / max(total, 1)
        segs.append(f'<rect x="{x:.1f}" y="52" width="{w:.1f}" height="12" rx="6" fill="{t[name]}"/>')
        clip.append(f'<rect x="{x:.1f}" y="52" width="{w:.1f}" height="12" rx="6"/>')
        labels.append(f'<text class="mono" x="{x:.1f}" y="88" font-size="12.5" fill="{t["muted"]}">'
                      f'<tspan fill="{t[name]}">{n}</tspan> {name}</text>')
        x += w + gap
    body = f"""
<defs>{gradient("g", t, 24, 200)}
  <linearGradient id="band" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="segs">{''.join(clip)}</clipPath>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{t['card']}" stroke="{t['faint']}"/>
<text class="mono" x="26" y="34" font-size="12.5" letter-spacing="2" fill="{t['muted']}">LEETCODE</text>
<text class="sans" x="26" y="86" font-size="44" font-weight="700" letter-spacing="-1" fill="url(#g)">{total}</text>
<text class="sans" x="{26 + 27 * len(str(total)) + 8}" y="86" font-size="16" fill="{t['muted']}">solved</text>
{''.join(segs)}
<g clip-path="url(#segs)"><rect class="sheen" x="0" y="52" width="120" height="12" fill="url(#band)"/></g>
{''.join(labels)}
<text class="mono" x="{W - 26}" y="34" font-size="11" text-anchor="end" fill="{t['muted']}">UPDATED {escape(st['as_of'])}</text>
"""
    return svg(W, H, body, style, f"LeetCode: {total} solved. {easy} easy, {medium} medium, {hard} hard. Updated {st['as_of']}.")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    st = leetcode_stats()
    files = {}
    for name, t in THEMES.items():
        files[f"header-{name}.svg"] = header(t)
        files[f"footer-{name}.svg"] = footer(t)
        files[f"leetcode-{name}.svg"] = leetcode(t, st)
        for p in PROJECTS:
            files[f"card-{p['slug']}-{name}.svg"] = card(p, t)
    for fname, text in files.items():
        (OUT / fname).write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
