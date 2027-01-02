"""Profile panels in the look of miguel.ulamander.com: black, white and orange, with the
portfolio's own lettering, photo, mountains, city and texts (portfolio/ folder).

    python3 scripts/hero/build_profile.py     -> assets/{hero,path,code,systems,badges}-{dark,light}[-mobile].svg
                                                 assets/link-{portfolio,web,linkedin,email}-{dark,light}.svg

Rules: every element's base style is a complete still picture, so the panel reads well
where animation is off; figures and texts are the ones published on the portfolio.
"""
from __future__ import annotations

import json
import os
import re

from design import ASSETS, DISPLAY, MONO, b64_file, esc, font_css, wrap, write_validated

HERE = os.path.dirname(os.path.abspath(__file__))
PF = os.path.join(HERE, "portfolio")
O = "#fe702d"


def pal(theme: str) -> dict:
    d = theme == "dark"
    return dict(d=d, bg="#000" if d else "#fff", fg="#fff" if d else "#111", mut="#a6a6a6" if d else "#5c5c5c",
                card="#0e0e0e" if d else "#f6f6f6", line="#2a2a2a" if d else "#dcdcdc", acc=O if d else "#c2410c",
                hill="#141211" if d else "#dedad7", win2="#a8663f" if d else "#ffb48f", rock="#1f1b1a" if d else "#e9e6e4", snow="#332d2b" if d else "#f8f7f6", far="#1f1d1c" if d else "#efedec",
                near="#191818" if d else "#e4e1df", win="#ffb27f" if d else "#fe702d", code="#d5d5d5" if d else "#333",
                off="#262626" if d else "#d9d9d9")


def T(x, y, s, size, fill, w=400, disp=False, mono=False, a="", extra="") -> str:
    fam = f' font-family="{DISPLAY}"' if disp else f' font-family="{MONO}"' if mono else ""
    an = f' text-anchor="{a}"' if a else ""
    ls = f' letter-spacing="{-0.03 * size:.2f}"' if disp else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" font-weight="{w}" fill="{fill}"{fam}{an}{ls}{extra}>{esc(s)}</text>'


def doc(W, H, p, label, body, css="") -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Manrope,system-ui,sans-serif" role="img" aria-label="{esc(label)}">
<style>{font_css()}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><clipPath id="r"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{p['bg']}"/>
{body}
</g>{'' if p['d'] else f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" stroke="{p["line"]}"/>'}
</svg>
'''


def art(name: str, p: dict) -> str:
    s = open(os.path.join(PF, name)).read()
    s = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", s.strip())
    fills = re.findall(r'(?:fill|stroke)="(#[0-9a-f]+)"', s)
    if name.startswith("montes"):
        new = [p["rock"], p["snow"], p["hill"]]
    else:
        new = [p["far"], p["near"], p["snow"], p["win"], p["win2"]]
    for old, n in zip(dict.fromkeys(fills), new):
        s = s.replace(f'"{old}"', f'"{n}"')
    return s


def cycle(name: str, i: int, n: int, step: float) -> str:
    """Item i of n is visible during its turn; the loop never shows two at once."""
    a, b = 100 * i / n, 100 * (i + 1) / n
    f = 0.35 / (n * step) * 100
    first = f"0%,{b - f:.2f}%{{opacity:1}}{b:.2f}%,{100 - f:.2f}%{{opacity:0}}100%{{opacity:1}}"
    rest = f"0%,{a:.2f}%{{opacity:0}}{a + f:.2f}%,{b - f:.2f}%{{opacity:1}}{b:.2f}%,100%{{opacity:0}}"
    last = f"0%,{a:.2f}%{{opacity:0}}{a + f:.2f}%,{100 - 2 * f:.2f}%{{opacity:1}}{100 - f:.2f}%,100%{{opacity:0}}"
    kf = first if i == 0 else last if i == n - 1 else rest
    return f"@keyframes {name}{i}{{{kf}}}.{name}{i}{{opacity:{int(i == 0)};animation:{name}{i} {n * step:g}s linear infinite}}"


# ------------------------------------------------------------------ hero
ASK = ["What about your warehouse?", "What about your bookings?", "What about your deliveries?", "What about your shop?"]
FACTS = [("500+", "clients and companies"), ("80+", "projects completed"), ("1000+", "automations built"),
         ("2000+", "hours of work saved"), ("154", "badges and certifications")]


def lettering(x, y, size, gap, p) -> tuple[str, float, float]:
    """MIGUEL's i has no dot of its own: the orange dot is where the wire starts."""
    dx, dy = x + 1.0508 * size, y - 0.695 * size
    ls = f' letter-spacing="{-0.04 * size:.2f}"'
    t = "".join(f'<text x="{x}" y="{yy:g}" font-size="{size}" font-weight="800" font-family="{DISPLAY}" fill="{p["fg"]}"{ls}>{s}</text>'
                for s, yy in (("Mıguel", y), ("Granados", y + gap)))
    return t, dx, dy


def hero(theme, mobile=False) -> str:
    p = pal(theme)
    W, H = (480, 850) if mobile else (960, 540)
    X = 24 if mobile else 48
    size, gap, y = (76, 72, 128) if mobile else (84, 80, 172)
    cx, cy, r = (240, 402, 150) if mobile else (735, 252, 180)
    ph = 372 if mobile else 440
    floor = 590 if mobile else 452
    pw = ph * 610 / 878
    name, dx, dy = lettering(X, y, size, gap, p)
    k = 0.6
    scene = (f'<g transform="translate({-240 if mobile else 0},{floor - 420 * k:g}) scale({k})">{art("montes.svg", p)}</g>'
             f'<g transform="translate({-240 if mobile else 0},{floor - 380 * k * .62:g}) scale({k},{k * .62:g})">{art("ciudad.svg", p)}</g>')
    shade = "" if mobile else (f'<linearGradient id="sh" x1="0" x2="1" y1="0" y2="0"><stop offset=".38" stop-color="{p["bg"]}"/>'
                               f'<stop offset=".62" stop-color="{p["bg"]}" stop-opacity="0"/></linearGradient>')
    uri = b64_file(os.path.join(PF, "miguel-s.webp"))
    if mobile:
        wire = f"M{dx:.1f} {dy:.1f}V{dy - 12:.1f}q0-8 8-8H{W - 40}q8 0 8 8V{cy - 8}q0 8-8 8H{cx + r}"
        end = (cx + r, cy)
    else:
        wire = f"M{dx:.1f} {dy:.1f}V98q0-10 10-10H495q10 0 10 10V232q0 10 10 10H{cx - r}"
        end = (cx - r, 242)
    css = ("@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}.w{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 1.4s .5s cubic-bezier(.6,0,.2,1) backwards}"
           "@keyframes run{0%{offset-distance:0%;opacity:0}6%,80%{opacity:1}100%{offset-distance:100%;opacity:0}}"
           f'.go{{offset-path:path("{wire}");opacity:0;animation:run 4.8s 2.2s linear infinite}}'
           "@keyframes on{50%{opacity:.35}}.on{animation:on 2.4s infinite}" + "".join(cycle("q", i, 4, 2.8) for i in range(4)))
    ly = floor + 44 if mobile else 306
    ask = "".join(f'<g class="q{i}">{T(X, ly + 66, a, 25, p["acc"], 700, disp=True)}</g>' for i, a in enumerate(ASK))
    if mobile:
        facts = "".join(T(X + (i % 3) * 148, ly + 118 + (i // 3) * 62, n, 23, p["acc"], 800, disp=True)
                        + T(X + (i % 3) * 148, ly + 138 + (i // 3) * 62, l, 12.5, p["mut"], 500)
                        for i, (n, l) in enumerate([(n, l.replace("clients and companies", "clients").replace("projects completed", "projects done")
                                                     .replace("hours of work saved", "hours saved").replace("badges and certifications", "badges and certifications"))
                                                    for n, l in FACTS]))
        role = T(X, 38, "AI Development Technician, founder of Ulamander", 14.5, p["mut"], 500)
    else:
        facts = "".join(T(X + i * 178, 496, n, 27, p["acc"], 800, disp=True) + T(X + i * 178, 517, l, 13, p["mut"], 500)
                        for i, (n, l) in enumerate(FACTS))
        role = T(X, 62, "AI Development Technician and founder of Ulamander", 15.5, p["mut"], 500)
    free = "" if mobile else (f'<circle class="on" cx="{X + 5}" cy="408" r="5" fill="{O}"/>'
                              + T(X + 20, 413, "Available for new projects and collaborations", 14.5, p["fg"], 600))
    body = f'''<defs>{shade}<linearGradient id="sun" x1="0" x2="1" y1="0" y2=".25"><stop offset="0" stop-color="{'#5a210a' if p['d'] else '#ffc3a3'}"/><stop offset=".55" stop-color="{O}"/><stop offset="1" stop-color="#ff8f57"/></linearGradient><clipPath id="fl"><rect width="{W}" height="{floor}"/></clipPath></defs>
<g clip-path="url(#fl)">{scene}{'' if mobile else f'<rect width="{W}" height="{floor}" fill="url(#sh)"/>'}
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#sun)"/>
<image href="{uri}" xlink:href="{uri}" x="{cx - pw / 2 + 6:.1f}" y="{floor - ph + 8}" width="{pw:.1f}" height="{ph}"/></g>
<rect y="{floor}" width="{W}" height="{H - floor}" fill="{p['bg']}"/><path d="M{X} {floor}H{W - X}" stroke="{p['line']}"/>
{role}{name}
<path class="w" pathLength="1" d="{wire}" fill="none" stroke="{O}" stroke-width="2"/><circle class="go" r="4" fill="{p['fg']}"/>
<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{size * .1075:.1f}" fill="{O}"/><circle cx="{end[0]}" cy="{end[1]}" r="5.5" fill="{p['bg']}" stroke="{p['fg']}" stroke-width="2.5"/>
{T(X, ly, "Over 500 clients", 25, p["fg"], 700, disp=True)}{T(X, ly + 32, "no longer do it by hand.", 25, p["fg"], 700, disp=True)}{ask}
{free}{facts}'''
    return doc(W, H, p, "Miguel Granados, AI Development Technician and founder of Ulamander. Over 500 clients no longer do it by hand.", body, css)


# ------------------------------------------------------------------ path
STOPS = [("2019", "I start coding", "Programming, networks and support"), ("2021", "I found Ulamander", "On-site work for local companies"),
         ("2023", "I move to Italy", "I run the company from here"), ("2024", "I go back to studying", "Software, AI, cloud and security"),
         ("Today", "Seven systems running", "Web, AI, automation and servers")]


def path(theme, mobile=False) -> str:
    p = pal(theme)
    if mobile:
        W, H, X = 480, 560, 24
        g = 196
        xs = None
    else:
        W, H, X = 960, 396, 48
        g = 262
    k = .36 if mobile else .5
    kx, ky = (.42, .29) if mobile else (.6, .42)
    left = f'<g transform="translate(0,{g - 420 * ky:g}) scale({kx},{ky})">{art("montes.svg", p)}</g>'
    right = f'<svg x="{W * .52:g}" y="{g - 300 * k:g}" width="{W * .48:g}" height="{300 * k:g}" viewBox="760 80 {W * .48 / k:g} 300">{art("ciudad.svg", p)}</svg>'
    head = T(X, 50 if mobile else 54, "From Peru to Italy, writing code", 24 if mobile else 28, p["fg"], 800, disp=True)
    css = "@keyframes tr{0%{transform:translateX(0);opacity:0}5%,88%{opacity:1}94%,100%{transform:translateX(VARpx);opacity:0}}.tr{opacity:0;animation:tr 9s linear infinite}"
    if mobile:
        css = "@keyframes td{0%{transform:translateY(0);opacity:0}5%,88%{opacity:1}94%,100%{transform:translateY(276px);opacity:0}}.tr{opacity:0;animation:td 9s linear infinite}"
        y0 = 236
        body = (f'<path d="M{X + 7} {y0}v276" stroke="{p["line"]}" stroke-width="2"/>' +
                "".join(f'<circle cx="{X + 7}" cy="{y0 + i * 69}" r="6" fill="{O}"/>' + T(X + 34, y0 + 6 + i * 69, a, 18, p["acc"], 800, disp=True)
                        + T(X + 104, y0 + 5 + i * 69, b, 16, p["fg"], 700) + T(X + 104, y0 + 26 + i * 69, c, 14, p["mut"])
                        for i, (a, b, c) in enumerate(STOPS)) + f'<circle class="tr" cx="{X + 7}" cy="{y0}" r="4" fill="{p["fg"]}"/>')
        ground = ""
    else:
        xs = [48, 222, 410, 586, 762]
        css = css.replace("VAR", str(xs[-1] - xs[0] + 40))
        ground = f'<path d="M{xs[0]} {g}H{W - X}" stroke="{p["line"]}" stroke-width="2"/><path d="M{xs[0]} {g}H{xs[-1]}" stroke="{O}" stroke-width="2"/>'
        body = "".join(f'<circle cx="{x + 6}" cy="{g}" r="6" fill="{O}"/>' + T(x, g + 40, a, 20, p["acc"], 800, disp=True)
                       + T(x, g + 64, b, 15, p["fg"], 700)
                       + "".join(T(x, g + 87 + j * 19, l, 13.5, p["mut"]) for j, l in enumerate(wrap(c, 20))) for x, (a, b, c) in zip(xs, STOPS))
        body += f'<circle class="tr" cx="{xs[0] + 6}" cy="{g}" r="4" fill="{p["fg"]}"/>'
    return doc(W, H, p, "From Peru to Italy, writing code: 2019, 2021, 2023, 2024 and today", left + right + ground + head + body, css)


# ------------------------------------------------------------------ code
def code_lines(x, y, code, size, lh, p) -> str:
    out = []
    for i, line in enumerate(code.split("\n")):
        bits = re.split(r'("[^"]*"|\'[^\']*\')', line)
        spans = "".join(f'<tspan fill="{p["acc"]}">{esc(b)}</tspan>' if j % 2 else esc(b) for j, b in enumerate(bits))
        out.append(f'<text xml:space="preserve" x="{x}" y="{y + i * lh:g}" font-size="{size}" font-family="{MONO}" fill="{p["code"]}">{spans}</text>')
    return "".join(out)


LOGOS = ["html5", "typescript", "javascript", "postgresql", "python", "php", "docker"]


def logo(i, x, y, size) -> str:
    u = b64_file(os.path.join(PF, "lang", LOGOS[i] + ".svg"))
    return f'<image href="{u}" xlink:href="{u}" x="{x:g}" y="{y:g}" width="{size}" height="{size}"/>'


def code(theme, mobile=False) -> str:
    p = pal(theme)
    L = json.load(open(os.path.join(PF, "booking.json")))
    n, step = len(L), 2.8
    css = "".join(cycle("c", i, n, step) for i in range(n))
    if mobile:
        W, H, X = 480, 500, 24
        wy, wh = 176, 300
        head = T(X, 50, "Seven languages", 26, p["fg"], 800, disp=True) + T(X, 80, "for a single booking", 26, p["fg"], 800, disp=True)
        rail = "".join(f'<rect x="{X + i * 62}" y="150" width="54" height="4" rx="2" fill="{p["off"]}"/><rect class="c{i}" x="{X + i * 62}" y="150" width="54" height="4" rx="2" fill="{O}"/>' for i in range(n))
        rows = "".join(f'<g class="c{i}">{logo(i, X, 114, 21)}{T(X + 32, 130, l["name"], 18, p["fg"], 800)}{T(W - X, 130, l["does"], 15, p["mut"], 500, a="end")}</g>' for i, l in enumerate(L))
        wx, ww, fs, lh, tx = X, W - 2 * X, 12, 21, X + 18
    else:
        W, H, X = 960, 456, 48
        wy, wh = 88, 328
        wx, ww, fs, lh, tx = 432, 480, 13, 22, 454
        head = T(X, 54, "Seven languages for a single booking", 28, p["fg"], 800, disp=True)
        rh = wh / n
        rail = f'<path d="M{X} {wy}V{wy + wh}" stroke="{p["line"]}" stroke-width="2"/>'
        rows = ""
        for i, l in enumerate(L):
            y = wy + i * rh + rh / 2
            rows += (f'<path class="c{i}" d="M{X} {wy + i * rh:.1f}v{rh:.1f}" stroke="{O}" stroke-width="3"/>'
                     + logo(i, X + 20, y - 11, 22) + T(X + 56, y + 5, l["name"], 16, p["mut"], 700) + f'<g class="c{i}">{T(X + 56, y + 5, l["name"], 16, p["fg"], 700)}</g>'
                     + T(X + 180, y + 5, l["does"], 14, p["mut"], 500))
    win = f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="12" fill="{p["card"]}" stroke="{p["line"]}"/><path d="M{wx} {wy + 40}H{wx + ww}M{wx} {wy + wh - 46}H{wx + ww}" stroke="{p["line"]}"/>'
    panes = "".join(f'<g class="c{i}">{T(tx, wy + 26, l["file"], 13, p["mut"], mono=True)}{code_lines(tx, wy + 68, l["code"], fs, lh if len(l["code"].splitlines()) < 10 else lh - 2, p)}'
                    f'{T(tx, wy + wh - 18, "→ " + l["out"].replace("  ", " "), 13.5, p["acc"], 600, mono=True)}</g>' for i, l in enumerate(L))
    return doc(W, H, p, "Seven languages for a single booking: HTML and CSS, TypeScript, JavaScript, SQL, Python, PHP, Bash and Docker", head + rail + rows + win + panes, css)


# ------------------------------------------------------------------ systems
SYSTEMS = [("Ulamander", "ulamander.com", "The company website in four languages, with demos to try."),
           ("Client area", "app.ulamander.com", "Projects, invoices, team tasks and support in one panel."),
           ("Real estate CRM", "inmobiliaria.ulamander.com", "Contacts, referral programme and AI agents for agencies."),
           ("Restauranti", "restauranti.ulamander.com", "QR menu, orders sent to the kitchen, till and bookings."),
           ("Ulamander PDF", "pdf.ulamander.com", "PDF editor for macOS, Windows and Android. Files stay on the device."),
           ("Baúl", "private", "Encrypted passwords, notes and documents on our own server."),
           ("Valuations and CRM", "live for an agency", "A valuation request becomes a contact with its follow-up."),
           ("Your project fits here", "free slot", "Tell me what wastes your time. I reply within 24 hours.")]


def systems(theme, mobile=False) -> str:
    p = pal(theme)
    W, X, cols = (480, 24, 1) if mobile else (960, 48, 2)
    tw = W - 2 * X if mobile else 424
    th, gy = 92, 12 if mobile else 16
    y0 = 108 if mobile else 88
    rows = 8 // cols
    H = y0 + rows * (th + gy) - gy + (28 if mobile else 40)
    css = "@keyframes led{0%,60%{opacity:1}70%{opacity:.25}80%{opacity:1}88%{opacity:.4}100%{opacity:1}}" + "".join(
        f".l{i}{{animation:led {1.9 + i * .37:.2f}s infinite}}" for i in range(7))
    head = (T(X, 48, "Seven systems running.", 26, p["fg"], 800, disp=True) + T(X, 78, "One free slot.", 26, p["acc"], 800, disp=True)) if mobile else (
        f'<text x="{X}" y="54" font-size="28" font-weight="800" letter-spacing="-.84" font-family="{DISPLAY}" fill="{p["fg"]}">Seven systems running. <tspan fill="{p["acc"]}">One free slot.</tspan></text>')
    out = []
    for i, (n, h, d) in enumerate(SYSTEMS):
        x, y = X + (i % cols) * (tw + 16), y0 + (i // cols) * (th + gy)
        free = i == 7
        frame = f'<rect x="{x + .75}" y="{y + .75}" width="{tw - 1.5}" height="{th - 1.5}" rx="10" fill="{"none" if free else p["card"]}" stroke="{O if free else p["line"]}" stroke-width="1.5"{" stroke-dasharray=\"6 6\"" if free else ""}/>'
        if free:
            grip = f'<path d="M{x + 34} {y + 36}v20M{x + 24} {y + 46}h20" stroke="{O}" stroke-width="2.5" stroke-linecap="round"/>'
        else:
            grip = "".join(f'<path d="M{x + 20 + j * 9} {y + 38}v34" stroke="{p["off"]}" stroke-width="3" stroke-linecap="round"/>' for j in range(4))
            grip += f'<circle class="l{i}" cx="{x + 22}" cy="{y + 22}" r="4" fill="{O}"/><circle cx="{x + 35}" cy="{y + 22}" r="4" fill="{p["off"]}"/>'
        tx = x + 68
        lines = next(w for w in (wrap(d, n) for n in range(22, 60)) if len(w) <= 2)
        two = len(lines) == 2
        body = T(tx, y + (30 if two else 38), n, 16.5, p["fg"], 800)
        body += "".join(T(tx, y + (52 if two else 62) + j * 19, l, 13.5, p["mut"]) for j, l in enumerate(lines))
        if not (mobile and len(h) > 26):
            body += T(x + tw - 16, y + (30 if two else 38), h, 11.5, p["acc"] if free else p["mut"], mono=True, a="end")
        out.append(frame + grip + body)
    return doc(W, H, p, "Seven systems running and one free slot: " + ", ".join(s[0] for s in SYSTEMS[:7]), head + "".join(out), css)


# ------------------------------------------------------------------ cipher
# Each cipher text is the real AES-256 output (openssl enc -aes-256-cbc -pbkdf2) of the card beside it.
CARDS = [("Invoice 0142", ["Web shop and booking", "1,240.00 EUR", "Due 15 January"],
          "U2FsdGVkX195sWkTVpB+JOPf16HX0DlcC3f5TIt6Y55Qf9Dcskwk9Z3z5jYsftCrCgaZVMhKkX5xVmYIhRIEqTkcvepCT0qSZNROZeE+4wU="),
         ("Message", ["Hi Ana, the kitchen", "opens at 19:30", "on Friday"],
          "U2FsdGVkX1+OPMlnnY//QDVP6DvI23mJ51VaNitBCIBzb9vPmp6nCAqJhcZkEfkEDDRUDWx0br8X4bSqlsZy0yp84rXJyGv9QCBniyIRpWs="),
         ("Password", ["Office router", "Rotate every", "90 days"],
          "U2FsdGVkX1/POT/YCB4zAc+CiZTSBWmwOYL+c0T3NpVl75m0WFsI8D1/mHe++BzwQJzKQIXgYxEP2HInZEeCcg=="),
         ("Contract", ["Signed by both", "parties", "Term 12 months"],
          "U2FsdGVkX18bsgTuFdhmmj8oZWyvsYdkz/RXtZMmFgX1aCdu3ximUI8CrAwKjNt6BpRGvhDmZoLM7JTywk4b3Q==")]


def cipher(theme, mobile=False) -> str:
    p = pal(theme)
    W, H, X = (480, 366, 24) if mobile else (960, 346, 48)
    cw, ch, gap = (212, 150, 20) if mobile else (252, 164, 24)
    y0 = 172 if mobile else 132
    line = W / 2
    pitch, n = cw + gap, len(CARDS)
    plain, enc = [], []
    for k in range(-n - 3, 3):          # enough cards on the left for a loop without gaps
        name, rows, secret = CARDS[k % n]
        x = k * pitch + line - cw / 2
        if x > W + 1:
            continue
        box = lambda st, fill: f'<rect x="{x + .75:g}" y="{y0 + .75}" width="{cw - 1.5}" height="{ch - 1.5}" rx="12" fill="{fill}" stroke="{st}" stroke-width="1.5"/>'
        plain.append(box(p["line"], p["card"]) + T(x + 20, y0 + 38, name, 18, p["fg"], 800)
                     + "".join(T(x + 20, y0 + 70 + j * 25, l, 15, p["code"], 500) for j, l in enumerate(rows)))
        per, rowh = (21, 21) if mobile else (24, 21)
        chunks = [secret[a:a + per] for a in range(0, len(secret), per)][:6 if not mobile else 5]
        enc.append(box(O, "#1a0b04" if p["d"] else "#fff4ee")
                   + "".join(T(x + 20, y0 + 36 + j * rowh, l, 14, p["acc"], 500, mono=True) for j, l in enumerate(chunks)))
    css = (f"@keyframes mv{{from{{transform:translateX(0)}}to{{transform:translateX({n * pitch}px)}}}}.mv{{animation:mv {n * 4.5:g}s linear infinite}}"
           "@keyframes sc{50%{opacity:.45}}.sc{animation:sc 1.6s ease-in-out infinite}")
    if mobile:
        head = (T(X, 48, "Goes in readable,", 25, p["fg"], 800, disp=True) + T(X, 78, "comes out encrypted", 25, p["acc"], 800, disp=True)
                + T(X, 112, "Documents, messages and passwords,", 14.5, p["mut"]) + T(X, 133, "in private managers such as Baúl.", 14.5, p["mut"]))
    else:
        head = (f'<text x="{X}" y="54" font-size="28" font-weight="800" letter-spacing="-.84" font-family="{DISPLAY}" fill="{p["fg"]}">Goes in readable, <tspan fill="{p["acc"]}">comes out encrypted</tspan></text>'
                + T(X, 84, "I build private managers such as Baúl, and apps that protect documents, messages and passwords.", 15, p["mut"]))
    a, b = y0 - 18, y0 + ch + 18
    body = (f'<defs><clipPath id="in"><rect width="{line}" height="{H}"/></clipPath><clipPath id="out"><rect x="{line}" width="{line}" height="{H}"/></clipPath>'
            f'<linearGradient id="bm" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{O}" stop-opacity="0"/><stop offset="1" stop-color="{O}" stop-opacity=".45"/></linearGradient></defs>'
            f'<g clip-path="url(#in)"><g class="mv">{"".join(plain)}</g></g><g clip-path="url(#out)"><g class="mv">{"".join(enc)}</g></g>'
            f'<rect class="sc" x="{line - 46}" y="{a}" width="46" height="{b - a}" fill="url(#bm)"/><path d="M{line} {a}V{b}" stroke="{O}" stroke-width="3" stroke-linecap="round"/>')
    return doc(W, H, p, "Goes in readable, comes out encrypted: documents, messages and passwords cross a scanner line and turn into AES-256 text", head + body, css)


# ------------------------------------------------------------------ badges
ISSUERS = [("Microsoft Learn", "microsoft.svg", 68), ("IBM SkillsBuild", "ibm.svg", 28), ("Anthropic", "anthropic.webp", 19),
           ("Databricks", "databricks.svg", 17), ("Google", "google.svg", 10), ("Fortinet", "fortinet.svg", 9),
           ("Oracle", "oracle-o.svg", 2), ("Hugging Face", "huggingface.svg", 1)]
TOTAL = sum(c for _, _, c in ISSUERS)
BADGES_ALT = f"{TOTAL} badges and certifications: " + ", ".join(f"{n} {c}" for n, _, c in ISSUERS)
MAIN = [("Oracle", "OCI 2026 Certified", "AI Foundations Associate"), ("Databricks", "Platform Architect", "AWS, Azure and Google Cloud"),
        ("Fortinet", "Certified Associate", "Cybersecurity")]


def hexagon(cx, cy, r) -> str:
    h = r * .866
    return f"M{cx:.1f} {cy - r:.1f}l{h:.1f} {r / 2:.1f}v{r:.1f}l{-h:.1f} {r / 2:.1f}l{-h:.1f} {-r / 2:.1f}v{-r:.1f}z"


def badges(theme, mobile=False) -> str:
    p = pal(theme)
    W, X = (480, 24) if mobile else (960, 48)
    head = T(X, 50 if mobile else 54, f"{TOTAL} badges and certifications", 25 if mobile else 28, p["fg"], 800, disp=True)
    out, y, n = [], 96 if mobile else 104, 0
    for i, (name, logo, c) in enumerate(ISSUERS):
        f = b64_file(os.path.join(PF, logo))
        tint = ' filter="url(#inv)"' if p["d"] and name in ("Anthropic", "IBM SkillsBuild") else ""
        out.append(f'<image href="{f}" xlink:href="{f}" x="{X}" y="{y - 11}" width="22" height="22"{tint}/>' + T(X + 34, y + 5, name, 16, p["fg"], 700)
                   + T(W - X, y + 7, str(c), 21, p["acc"], 800, disp=True, a="end"))
        if mobile:
            per, r, px, x0, yy = 34, 5.4, 12.8, X + 5, y + 30
        else:
            per, r, px, x0, yy = 68, 4.3, 9.46, 232, y
        d = "".join(hexagon(x0 + (j % per) * px, yy + (j // per) * 14, r) for j in range(c))
        out.append(f'<path class="h{i}" d="{d}" fill="{O}"/>')
        y += (50 + 14 * ((c - 1) // per + 1)) if mobile else 40
    css = "@keyframes hx{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0)}}" + "".join(f".h{i}{{animation:hx {.5 + 1.2 * c / 68:.2f}s {.2 + i * .25:.2f}s ease-out backwards}}" for i, (_, _, c) in enumerate(ISSUERS))
    y += 0 if mobile else 4
    out.append(f'<path d="M{X} {y - 14}H{W - X}" stroke="{p["line"]}"/>')
    for j, (who, a, b) in enumerate(MAIN):
        if mobile:
            yy = y + 18 + j * 50
            out.append(T(X, yy, who, 15, p["acc"], 700) + T(X + 100, yy, a, 15, p["fg"], 700) + T(X + 100, yy + 20, b, 14, p["mut"]))
        else:
            x = X + j * 300
            out.append(T(x, y + 22, who, 14, p["acc"], 700) + T(x, y + 45, a, 16.5, p["fg"], 700) + T(x, y + 66, b, 14.5, p["mut"]))
    H = y + (164 if mobile else 100)
    return doc(W, H, p, BADGES_ALT, '<defs><filter id="inv" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0"/></filter></defs>' + head + "".join(out), css)


# ------------------------------------------------------------------ links
LINKS = [("portfolio", "See my portfolio", 176, True), ("web", "ulamander.com", 156, False), ("linkedin", "LinkedIn", 112, False),
         ("email", "info@ulamander.com", 196, False)]


def link(theme, text, w, main) -> str:
    p = pal(theme)
    fill, stroke, fg = ("#cf4a10", "#cf4a10", "#fff") if main else (p["bg"], "#3a3a3a" if p["d"] else "#c9c9c9", p["fg"])
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 46" width="{w}" height="46" role="img" aria-label="{esc(text)}">'
            f'<style>{font_css(display=False)}</style><rect x=".75" y=".75" width="{w - 1.5}" height="44.5" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{w / 2:g}" y="28.5" text-anchor="middle" font-family="Manrope,system-ui,sans-serif" font-size="15.5" font-weight="700" fill="{fg}">{esc(text)}</text></svg>\n')


if __name__ == "__main__":
    for th in ("dark", "light"):
        for name, fn in (("hero", hero), ("path", path), ("code", code), ("systems", systems), ("cipher", cipher), ("badges", badges)):
            write_validated(os.path.join(ASSETS, f"{name}-{th}.svg"), fn(th))
            write_validated(os.path.join(ASSETS, f"{name}-{th}-mobile.svg"), fn(th, True))
        for name, text, w, main in LINKS:
            write_validated(os.path.join(ASSETS, f"link-{name}-{th}.svg"), link(th, text, w, main))
    print("wrote + validated the portfolio-style panels")
