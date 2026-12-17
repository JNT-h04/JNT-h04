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
from math import cos, pi, sin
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


# ---------------------------------------------------------------- voice agent
# The header is a voice agent mid-conversation: a breathing orb ringed by
# audio bars, ripples spreading as it speaks, and a live voice wave under
# the tagline. All of it is decoration: every element is
# drawn in a visible state and the text never depends on an animation.


def blend(c1: str, c2: str, u: float) -> str:
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * u):02x}" for x, y in zip(a, b))


def speech_level(rng: random.Random, u: float) -> float:
    """0..1, loud in bursts like syllables, quiet in between."""
    return (0.35 + 0.65 * abs(sin(u * 5 * pi + 1.3)) ** 1.5) * (0.55 + 0.45 * rng.random())


VOICE_STYLE = """
  .eq { animation: eq ease-in-out infinite alternate; transform-box: fill-box; transform-origin: 50% 100%; }
  .eqc { animation: eq ease-in-out infinite alternate; transform-box: fill-box; transform-origin: 50% 50%; }
  @keyframes eq { from { transform: scaleY(.3); } to { transform: scaleY(1); } }
  .ring { animation: ring 3.2s ease-out infinite; transform-box: fill-box; transform-origin: 50% 50%; }
  @keyframes ring { from { transform: scale(1); opacity: .55; } to { transform: scale(2.3); opacity: 0; } }
  .breathe { animation: breathe 2.6s ease-in-out infinite; transform-box: fill-box; transform-origin: 50% 50%; }
  @keyframes breathe { 50% { transform: scale(1.07); } }
"""


def orb(t: dict, cx: float, cy: float, rng: random.Random) -> str:
    n, r0 = 56, 50
    bars = []
    for i in range(n):
        ang = 360 * i / n
        length = 8 + 24 * speech_level(rng, i / n)
        colour = blend(t["a"], t["b"], (1 - cos(2 * pi * i / n)) / 2)
        dur = rng.uniform(0.45, 1.1)
        bars.append(
            f'<g transform="translate({cx} {cy}) rotate({ang:.1f})"><rect class="eq" x="-1.6" y="{-(r0 + length):.1f}" '
            f'width="3.2" height="{length:.1f}" rx="1.6" fill="{colour}" '
            f'style="animation-duration:{dur:.2f}s;animation-delay:{-rng.uniform(0, dur):.2f}s"/></g>'
        )
    return f"""
<circle cx="{cx}" cy="{cy}" r="120" fill="url(#halo)"/>
<circle class="ring" cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{t['b']}" stroke-width="1.5"/>
<circle class="ring" cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{t['a']}" stroke-width="1.5" style="animation-delay:-1.6s"/>
{''.join(bars)}
<circle class="breathe" cx="{cx}" cy="{cy}" r="38" fill="url(#core)"/>
<circle cx="{cx - 11}" cy="{cy - 12}" r="9" fill="#ffffff" opacity=".22"/>"""


def voice_defs(t: dict, cx: float, cy: float) -> str:
    return f"""
  <radialGradient id="core" cx="{cx - 10}" cy="{cy - 12}" r="52" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{t['head']}"/><stop offset=".45" stop-color="{t['b']}"/><stop offset="1" stop-color="{t['a']}"/>
  </radialGradient>
  <radialGradient id="halo" cx="{cx}" cy="{cy}" r="120" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{t['b']}" stop-opacity=".22"/><stop offset="1" stop-color="{t['b']}" stop-opacity="0"/>
  </radialGradient>"""


# ---------------------------------------------------------------- header
def header(t: dict) -> str:
    W, H = 830, 260
    rng = random.Random(7)
    cx, cy, tx = 150, 130, 292
    # A live voice wave under the tagline: bars bounce like speech, and a bright
    # shimmer sweeps along them. The shimmer is a second copy of the same bars
    # (same timings, so they move together) filled with a moving highlight.
    wy, x0, x1 = 214, tx + 20, W - 40
    base, shine = [], []
    for x in range(x0, x1, 6):
        u = (x - x0) / (x1 - x0)
        half = 2.5 + 16 * speech_level(rng, u) * (0.4 + 0.6 * sin(pi * min(1, u * 1.15)) ** 0.6)
        dur = rng.uniform(0.4, 1.0)
        anim = f'style="animation-duration:{dur:.2f}s;animation-delay:{-rng.uniform(0, dur):.2f}s"'
        bar = f'x="{x}" y="{wy - half:.1f}" width="3" height="{2 * half:.1f}" rx="1.5"'
        base.append(f'<rect class="eqc" {bar} fill="{blend(t["a"], t["b"], u)}" {anim}/>')
        shine.append(f'<rect class="eqc" {bar} fill="url(#shine)" {anim}/>')
    wave = f"""
<circle class="live" cx="{tx + 5}" cy="{wy}" r="5" fill="{t['hard']}"/>
<circle class="live-ring" cx="{tx + 5}" cy="{wy}" r="5" fill="none" stroke="{t['hard']}" stroke-width="1.5"/>
{''.join(base)}
<g>{''.join(shine)}</g>"""
    style = VOICE_STYLE + """
  .blink { animation: blink 1.1s steps(2, start) infinite; }
  @keyframes blink { to { visibility: hidden; } }
  .live { animation: live 1.6s ease-in-out infinite; }
  @keyframes live { 50% { opacity: .35; } }
  .live-ring { animation: ring 1.6s ease-out infinite; transform-box: fill-box; transform-origin: 50% 50%; }
"""
    body = f"""
<defs>{gradient("g", t, tx, tx + 300)}{voice_defs(t, cx, cy)}
  <linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="140" y2="0">
    <stop offset="0" stop-color="{t['head']}" stop-opacity="0"/><stop offset=".5" stop-color="{t['head']}" stop-opacity=".95"/><stop offset="1" stop-color="{t['head']}" stop-opacity="0"/>
    <animateTransform attributeName="gradientTransform" type="translate" from="{x0 - 160} 0" to="{x1 + 20} 0" dur="3.2s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{t['card']}" stroke="{t['faint']}"/>
{orb(t, cx, cy, rng)}
<text class="mono" x="{tx}" y="66" font-size="12.5" letter-spacing="2.5" fill="{t['muted']}">AI / ML ENGINEER  ·  VIT CHENNAI</text>
<text class="sans" x="{tx - 3}" y="136" font-size="66" font-weight="700" letter-spacing="-2" fill="{t['text']}">Janit B<tspan class="blink" fill="url(#g)">_</tspan></text>
<text class="sans" x="{tx}" y="172" font-size="16" fill="{t['muted']}">I build machine learning systems, from raw data to working software.</text>
{wave}
"""
    return svg(W, H, body, style, "Janit B. AI / ML engineer, VIT Chennai. "
               "I build machine learning systems, from raw data to working software.")


def footer(t: dict) -> str:
    """A small live voice-level meter."""
    W, H = 830, 30
    rng = random.Random(11)
    bars = []
    for i, x in enumerate(range(0, W, 7)):
        u = x / W
        half = 2 + 11 * speech_level(rng, u) * (0.35 + 0.65 * sin(pi * u))
        dur = rng.uniform(0.5, 1.2)
        bars.append(f'<rect class="eqc" x="{x}" y="{15 - half:.1f}" width="3" height="{2 * half:.1f}" rx="1.5" '
                    f'fill="{blend(t["a"], t["b"], u)}" opacity=".7" '
                    f'style="animation-duration:{dur:.2f}s;animation-delay:{-rng.uniform(0, dur):.2f}s"/>')
    return svg(W, H, "".join(bars), VOICE_STYLE, "")


# ---------------------------------------------------------------- project cards
# Each card links to the project's own repository, so the text describes what
# that repository contains. Every number is copied from that repository.
PROJECTS = [
    dict(n="01", code="ECHO", title="Meeting assistant", slug="echo",
         lines=["Who said what, plus decisions and action", "items, each linked to the moment it was said."],
         metric="99.0%", note="of words on the right speaker  ·  Gemini: 81.6%"),
    dict(n="02", code="SENTINEL", title="Fraud detection", slug="sentinel",
         lines=["XGBoost and LightGBM on 875,347 card", "transactions, tested on later weeks."],
         metric="0.51 → 0.63", note="PR-AUC once the card's fraud history is added"),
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
