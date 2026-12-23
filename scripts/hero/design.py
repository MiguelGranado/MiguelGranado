"""Shared design system for every generated profile SVG (hero, contact bar,
about, projects, credentials). One palette, one font stack, one window chrome,
one set of helpers — so the README reads as a single designed surface instead
of a stack of unrelated images.

Rules learned the hard way (see DOCUMENTACION-TECNICA.md):
- Valid XML only: every user-facing string goes through esc().
- No CSS classes on <image> elements: a class that matches a display:none rule
  (even behind an inactive @media) stops the image from decoding at all.
- Animations: base attribute = final value, <animate> only interpolates FROM 0,
  so the SVG is correct even where SMIL never runs.
- Mobile is a separate, narrower SVG selected by <picture><source media> in the
  README — @media inside an SVG loaded via <img> is not reliable.
"""
from __future__ import annotations

import base64
import html
import os
import re

ACCENT, SOFT, SKY, GREEN = "#fe702d", "#fbbf24", "#38BDF8", "#22C55E"

# Canvas sizes. GitHub renders the README at 846 CSS px on desktop (>=1280
# viewport) and ~308 px on a 390 px phone, so a 960-wide desktop canvas shows
# at ~0.88x and the 480-wide mobile canvas at ~0.64-0.75x. The README switches
# to the mobile files below 1100 px viewport (narrow laptops/tablets too).
DESK_W, DESK_X = 960, 48
MOB_W, MOB_X = 480, 24
SANS = "Manrope,ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,sans-serif"
DISPLAY = "Montserrat,ui-sans-serif,system-ui,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, "..", "..", "assets"))   # every generated SVG lives here
_ID_RE = re.compile(r'id="([^"]+)"')
_VIEWBOX_RE = re.compile(r'viewBox="([-\d.]+)\s+([-\d.]+)\s+([\d.]+)\s+([\d.]+)"')


def palette(theme: str) -> dict:
    dark = theme == "dark"
    return {
        "dark": dark,
        "s": "D" if dark else "L",
        "outer": "#000000" if dark else "#FFFFFF",
        "panel_a": "#000000" if dark else "#FFFFFF",
        "panel_b": "#000000" if dark else "#FFFFFF",
        "bar": "#0E0E0E" if dark else "#F6F6F6",
        "heading": "#FFFFFF" if dark else "#111111",
        "body": "#D0D0D0" if dark else "#333333",
        "muted": "#A6A6A6" if dark else "#5C5C5C",
        "box": "#0E0E0E" if dark else "#F6F6F6",
        "box_stroke": "#2A2A2A" if dark else "#DCDCDC",
        "quote_bg": "#0E0E0E" if dark else "#F6F6F6",
        "pill_bg": "#1A1A1A" if dark else "#F1F1F1",
        "pill_tx": "#FFFFFF" if dark else "#111111",
        "cred_bg": "#0E0E0E" if dark else "#F6F6F6",
        "cred_stroke": "#2A2A2A" if dark else "#DCDCDC",
        "tag_tx": "#D0D0D0" if dark else "#333333",
        "ring_bg": "#2A2A2A" if dark else "#DCDCDC",
        "accent_tx": ACCENT if dark else "#C2410C",
    }


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def text_w(s: str, size: float, bold: bool = False, mono: bool = False) -> float:
    """Rough rendered width for layout (no font metrics available at build
    time). Deliberately a little generous so nothing clips."""
    k = 0.61 if mono else (0.58 if bold else 0.54)
    return len(s) * size * k


def wrap(text: str, max_chars: int) -> list[str]:
    """Word-wrap without truncation — callers size the box to fit the lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if len(trial) > max_chars and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def asset(*parts: str) -> str:
    return os.path.join(HERE, *parts)


def b64_file(path: str) -> str:
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    mime = {"png": "image/png", "svg": "image/svg+xml", "jpg": "image/jpeg", "webp": "image/webp"}.get(ext, "image/png")
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def font_css(display: bool = True) -> str:
    """The portfolio's typefaces, embedded: an SVG shown by <img> can't load files."""
    faces = [("Manrope", "400 800", "manrope-normal.woff2")] + ([("Montserrat", "400 900", "montserrat-normal.woff2")] if display else [])
    out = ""
    for fam, weights, name in faces:
        with open(asset("portfolio", name), "rb") as f:
            data = base64.b64encode(f.read()).decode()
        out += f"@font-face{{font-family:{fam};font-weight:{weights};src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    return out


def image(path: str, x: float, y: float, w: float, h: float) -> str:
    """Raster/SVG embedded as a data URI. No class attribute, ever (see module doc)."""
    uri = b64_file(path)
    return (f'<image href="{uri}" xlink:href="{uri}" x="{x:.1f}" y="{y:.1f}" '
            f'width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="xMidYMid meet"/>')


def load_icon(name: str, path: str):
    """(inner_markup, min_x, min_y, width, height) from the icon's own viewBox —
    source icons use very different viewBoxes (24x24, 100x100, 228x120...)."""
    with open(path) as f:
        svg = f.read()
    m = _VIEWBOX_RE.search(svg)
    vx, vy, vw, vh = (float(g) for g in m.groups()) if m else (0.0, 0.0, 100.0, 100.0)
    root = re.match(r"\s*<svg[^>]*>", svg)
    # Root presentation attributes (e.g. fill="none") must survive inlining,
    # or stroke-only paths fall back to a solid black fill.
    root_attrs = " ".join(re.findall(r'(?:fill|stroke|stroke-width|stroke-linecap|stroke-linejoin)="[^"]*"',
                                     root.group(0))) if root else ""
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", svg.strip())
    inner = re.sub(r"<title>.*?</title>", "", inner)
    for old_id in set(_ID_RE.findall(inner)):
        new_id = f"ic_{name}_{old_id}"
        inner = inner.replace(f'id="{old_id}"', f'id="{new_id}"')
        inner = inner.replace(f"url(#{old_id})", f"url(#{new_id})")
    if root_attrs:
        inner = f"<g {root_attrs}>{inner}</g>"
    return inner, vx, vy, vw, vh


def icon(path: str, x: float, y: float, size: float, fill: str | None = None) -> str:
    """Inline vector icon scaled + centered in a size x size box. `fill` tints
    single-colour (simple-icons style) glyphs; multi-colour icons keep theirs.
    Internal ids are keyed by icon + position: unique within one SVG and
    deterministic, so regenerating never produces a spurious diff."""
    key = re.sub(r"[^a-z0-9]+", "", os.path.basename(path).lower())
    inner, vx, vy, vw, vh = load_icon(f"{key}_{x:.0f}_{y:.0f}", path)
    scale = size / max(vw, vh)
    ox = x + (size - vw * scale) / 2 - vx * scale
    oy = y + (size - vh * scale) / 2 - vy * scale
    fill_attr = f' fill="{fill}"' if fill else ""
    return f'<g transform="translate({ox:.2f},{oy:.2f}) scale({scale:.4f})"{fill_attr}>{inner}</g>'


def section_label(x: float, y: float, text: str, p: dict) -> str:
    return (f'<text x="{x}" y="{y}" font-size="11" letter-spacing="2.5" font-weight="700" '
            f'fill="{p["accent_tx"]}">{esc(text)}</text>')


def window(W: int, H: int, p: dict, title: str, body: str, *, chrome: bool = True,
           glow=("85%", "15%"), label: str = "Miguel Granados") -> str:
    """Full SVG document: one plain panel, black or white, like the portfolio."""
    edge = "" if p["dark"] else f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" stroke="{p["box_stroke"]}"/>'
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet" font-family="{SANS}" role="img" aria-label="{esc(label)}">
<style>{font_css()}</style>
<rect width="{W}" height="{H}" rx="14" fill="{p['outer']}"/>
{body}
{edge}
</svg>
'''


def rule_id(p: dict, W: int) -> str:
    return f"rule{p['s']}{W}"


def write_validated(path: str, svg: str) -> None:
    """Build the string first, then write (a crash never leaves a truncated
    file), then parse it back so invalid XML fails the build."""
    from xml.etree import ElementTree as ET
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        f.write(svg)
    ET.parse(path)
