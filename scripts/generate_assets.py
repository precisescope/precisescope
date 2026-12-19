#!/usr/bin/env python3
"""Generate the Catppuccin-themed SVG assets used by the profile README.

Run from the repo root:

    python scripts/generate_assets.py

The palette is Catppuccin Mocha (the flavor in use). Every asset is a
self-contained SVG written to ./assets/.
"""
from __future__ import annotations

import base64
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

MOCHA = {
    "rosewater": "#f5e0dc", "flamingo": "#f2cdcd", "pink": "#f5c2e7",
    "mauve": "#cba6f7", "red": "#f38ba8", "maroon": "#eba0ac",
    "peach": "#fab387", "yellow": "#f9e2af", "green": "#a6e3a1",
    "teal": "#94e2d5", "sky": "#89dceb", "sapphire": "#74c7ec",
    "blue": "#89b4fa", "lavender": "#b4befe", "text": "#cdd6f4",
    "subtext1": "#bac2de", "subtext0": "#a6adc8", "overlay2": "#9399b2",
    "overlay1": "#7f849c", "overlay0": "#6c7086", "surface2": "#585b70",
    "surface1": "#45475a", "surface0": "#313244", "base": "#1e1e2e",
    "mantle": "#181825", "crust": "#11111b",
}

FLAVORS = {
    "Latte": dict(base="#eff1f5", text="#4c4f69", subtext="#6c6f85",
                  surface="#ccd0da", accents=["#d20f39", "#fe640b", "#8839ef", "#1e66f5"]),
    "Frappe": dict(base="#303446", text="#c6d0f5", subtext="#a5adce",
                   surface="#414559", accents=["#e78284", "#ef9f76", "#ca9ee6", "#8caaee"]),
    "Macchiato": dict(base="#24273a", text="#cad3f5", subtext="#a5adcb",
                      surface="#363a4f", accents=["#ed8796", "#f5a97f", "#c6a0f6", "#8aadf4"]),
    "Mocha": dict(base="#1e1e2e", text="#cdd6f4", subtext="#a6adc8",
                  surface="#313244", accents=["#f38ba8", "#fab387", "#cba6f7", "#89b4fa"]),
}

MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "Inter, ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

M = MOCHA


# ----------------------------------------------------------------------------
# tiny SVG helpers
# ----------------------------------------------------------------------------
def rect(x, y, w, h, fill, rx=0, stroke=None, sw=1, opacity=None):
    a = [f'x="{x}"', f'y="{y}"', f'width="{w}"', f'height="{h}"', f'fill="{fill}"']
    if rx:
        a.append(f'rx="{rx}"')
    if stroke:
        a += [f'stroke="{stroke}"', f'stroke-width="{sw}"']
    if opacity is not None:
        a.append(f'opacity="{opacity}"')
    return f"<rect {' '.join(a)}/>"


def circle(cx, cy, r, fill):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'


def txt(x, y, s, fill, size=13, family=MONO, weight=400, anchor="start", spacing=None, opacity=None):
    a = [f'x="{x}"', f'y="{y}"', f'font-family="{family}"', f'font-size="{size}"', f'fill="{fill}"']
    if weight != 400:
        a.append(f'font-weight="{weight}"')
    if anchor != "start":
        a.append(f'text-anchor="{anchor}"')
    if spacing:
        a.append(f'letter-spacing="{spacing}"')
    if opacity is not None:
        a.append(f'opacity="{opacity}"')
    return f'<text {" ".join(a)}>{escape(s)}</text>'


def svg(width, height, label, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">\n'
        f"<title>{escape(label)}</title>\n" + "\n".join(body) + "\n</svg>\n"
    )


def write(name, content):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(content, encoding="utf-8")
    print(f"wrote assets/{name}")


# ----------------------------------------------------------------------------
# HUD panel
# ----------------------------------------------------------------------------
def panel(name, title, accent, rows, index=None, width=480):
    pad = 24
    y = 56
    body = [rect(1, 1, width - 2, 0, M["mantle"], rx=14, stroke=M["surface1"], sw=1.5)]
    body.append(rect(pad, 22, 8, 8, accent, rx=2))
    body.append(txt(pad + 16, 31, title, accent, size=12, family=SANS, weight=700, spacing=2.5))
    if index:
        body.append(txt(width - pad, 31, index, M["overlay0"], size=11, anchor="end"))

    for row in rows:
        kind = row[0]
        if kind == "kv":
            _, label, value = row
            body.append(txt(pad, y, label, M["subtext0"], size=12, spacing=0.5))
            body.append(txt(152, y, value, M["text"]))
            y += 27
        elif kind == "bars":
            _, label, filled, total, value = row
            body.append(txt(pad, y, label, M["subtext0"], size=12))
            bx = 92
            for i in range(total):
                body.append(rect(bx + i * 17, y - 9, 13, 9,
                                 accent if i < filled else M["surface0"], rx=2))
            if value:
                body.append(txt(width - pad, y, value, M["overlay1"], size=11, anchor="end"))
            y += 27
        elif kind == "marker":
            _, marker, color, s = row
            body.append(txt(pad, y, marker, color))
            body.append(txt(pad + 24, y, s, M["text"]))
            y += 27
        elif kind == "quest":
            _, num, s = row
            body.append(txt(pad, y, "▸", accent))
            body.append(txt(pad + 22, y, num, M["overlay1"], size=12))
            body.append(txt(pad + 54, y, s, M["text"]))
            y += 27
        elif kind == "text":
            _, s, color = row
            body.append(txt(pad, y, s, color or M["text"]))
            y += 24
        elif kind == "divider":
            body.append(f'<line x1="{pad}" y1="{y - 12}" x2="{width - pad}" y2="{y - 12}" '
                        f'stroke="{M["surface0"]}" stroke-width="1"/>')
            y += 12
        elif kind == "gap":
            y += row[1]
        else:  # pragma: no cover
            raise ValueError(kind)

    height = y - 4
    body[0] = rect(1, 1, width - 2, height - 2, M["mantle"], rx=14, stroke=M["surface1"], sw=1.5)
    write(name, svg(width, height, title, body))


# ----------------------------------------------------------------------------
# banner
# ----------------------------------------------------------------------------
def banner():
    w, h = 900, 220
    body = [
        rect(0, 0, w, h, M["base"]),
        # soft glow behind the title
        '<defs><linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{M["mauve"]}"/><stop offset="0.35" stop-color="{M["blue"]}"/>'
        f'<stop offset="0.65" stop-color="{M["teal"]}"/><stop offset="1" stop-color="{M["peach"]}"/>'
        "</linearGradient>"
        '<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">'
        f'<stop offset="0" stop-color="{M["mauve"]}" stop-opacity="0.20"/>'
        f'<stop offset="1" stop-color="{M["base"]}" stop-opacity="0"/>'
        "</radialGradient></defs>",
        f'<ellipse cx="450" cy="100" rx="380" ry="90" fill="url(#glow)"/>',
    ]

    # helmet mascot with a pixel smiley (animated)
    ox, oy = 26, 25  # face pixel grid origin (7x7 grid of 4px pixels)

    def pix(c, r, extra=""):
        return (f'<rect x="{ox + c * 4}" y="{oy + r * 4}" width="3" height="3" rx="0.6" '
                f'fill="{M["yellow"]}">{extra}</rect>')

    blink = ('<animate attributeName="opacity" values="1;1;0;1" '
             'keyTimes="0;0.86;0.92;1" dur="4.2s" repeatCount="indefinite"/>')
    face = "".join(
        [pix(c, r, blink) for c, r in ((1, 1), (2, 1), (1, 2), (2, 2),
                                      (4, 1), (5, 1), (4, 2), (5, 2))]
        + [pix(1, 4), pix(5, 4), pix(2, 5), pix(3, 5), pix(4, 5)]
    )

    body += [
        '<g transform="translate(72,64) scale(1.45)">',
        "<g>",
        '<animateTransform attributeName="transform" type="translate" '
        'values="0 0;0 2.5;0 0" dur="3.6s" repeatCount="indefinite"/>',
        # side pods
        rect(1, 38, 9, 18, M["surface0"], rx=4, stroke=M["surface1"], sw=1),
        rect(70, 38, 9, 18, M["surface0"], rx=4, stroke=M["surface1"], sw=1),
        # shell
        f'<path d="M10 46 Q10 10 40 10 Q70 10 70 46 L70 54 Q70 66 56 66 L24 66 Q10 66 10 54 Z" '
        f'fill="{M["surface1"]}" stroke="{M["mauve"]}" stroke-width="1.5"/>',
        # beacon
        f'<circle cx="40" cy="8" r="3" fill="{M["peach"]}">'
        '<animate attributeName="opacity" values="1;0.25;1" dur="2.4s" repeatCount="indefinite"/>'
        "</circle>",
        # visor
        rect(13, 20, 54, 38, "none", rx=17, stroke=M["mauve"], sw=2),
        rect(16, 23, 48, 32, M["crust"], rx=14),
        f'<path d="M22 31 Q26 24 35 23" stroke="#ffffff" stroke-opacity="0.08" stroke-width="3" '
        'fill="none" stroke-linecap="round"/>',
        face,
        "</g>",
        "</g>",
    ]

    body += [
        txt(220, 108, "PRECISESCOPE", M["text"], size=52, family=SANS, weight=800, spacing=6),
        txt(222, 143, "TERMINAL ENJOYER  ·  PLAYER 1  ·  CLI-FIRST", M["subtext0"],
            size=13, spacing=3.5),
        # flavor tag
        rect(716, 24, 160, 28, M["surface0"], rx=14),
        txt(796, 42, "CATPPUCCIN · MOCHA", M["subtext1"], size=10, anchor="middle", spacing=1.5),
        # pastel accent line
        rect(0, h - 5, w, 5, "url(#accent)"),
    ]
    write("banner.svg", svg(w, h, "PRECISESCOPE · Terminal Enjoyer", body))


# ----------------------------------------------------------------------------
# flavor strip
# ----------------------------------------------------------------------------
def flavors():
    w, h = 480, 132
    body = [rect(0, 0, w, h, "none")]
    cw, ch, gap = 104, 88, 10
    x0 = (w - (4 * cw + 3 * gap)) / 2
    for i, (name, f) in enumerate(FLAVORS.items()):
        x = x0 + i * (cw + gap)
        active = name == "Mocha"
        body.append(rect(x, 16, cw, ch, f["base"], rx=12,
                         stroke=M["mauve"] if active else f["surface"], sw=2 if active else 1.5))
        body.append(txt(x + cw / 2, 42, name.upper(), f["text"], size=11, family=SANS,
                        weight=700, anchor="middle", spacing=1.5))
        for j, c in enumerate(f["accents"]):
            body.append(circle(x + cw / 2 - 21 + j * 14, 60, 4, c))
        body.append(txt(x + cw / 2, 84, "IN USE" if active else f"FLAVOR 0{i + 1}",
                        M["mauve"] if active else f["subtext"], size=9, anchor="middle",
                        spacing=1.5))
    write("flavors.svg", svg(w, h, "Catppuccin flavors: Latte, Frappe, Macchiato, Mocha (in use)", body))


# ----------------------------------------------------------------------------
# player card
# ----------------------------------------------------------------------------
def player_card():
    w, h = 480, 336
    avatar = base64.b64encode((ASSETS / "avatar.png").read_bytes()).decode()
    body = [
        rect(1, 1, w - 2, h - 2, M["mantle"], rx=14, stroke=M["surface1"], sw=1.5),
        # avatar frame with pixel corner blocks
        rect(24, 26, 120, 120, M["surface0"], rx=10),
        f'<image x="28" y="30" width="112" height="112" href="data:image/png;base64,{avatar}"/>',
        rect(20, 22, 12, 12, M["pink"], rx=2),
        rect(136, 22, 12, 12, M["mauve"], rx=2),
        rect(20, 138, 12, 12, M["mauve"], rx=2),
        rect(136, 138, 12, 12, M["pink"], rx=2),
        # name + class
        txt(168, 60, "precisescope", M["text"], size=24, family=SANS, weight=800),
        txt(168, 86, "TERMINAL ENJOYER", M["mauve"], size=11, spacing=2.5),
        # chips
        rect(168, 100, 96, 22, M["surface0"], rx=11),
        circle(182, 111, 3.5, M["green"]),
        txt(192, 115, "ONLINE", M["subtext1"], size=10, spacing=1),
        rect(272, 100, 86, 22, M["surface0"], rx=11),
        txt(315, 115, "LV. ???", M["subtext1"], size=10, anchor="middle", spacing=1),
        # divider
        f'<line x1="24" y1="166" x2="{w - 24}" y2="166" stroke="{M["surface0"]}" stroke-width="1"/>',
    ]
    attrs = [
        ("CLASS", "Terminal Enjoyer"),
        ("GUILD", "Open Source"),
        ("RACE", "Human"),
        ("ALIGNMENT", "CLI-first"),
        ("LOCATION", "Somewhere in the terminal"),
    ]
    y = 196
    for label, value in attrs:
        body.append(txt(28, y, label, M["subtext0"], size=12, spacing=0.5))
        body.append(txt(152, y, value, M["text"]))
        y += 28
    write("player-card.svg", svg(w, h, "Player card for precisescope", body))


# ----------------------------------------------------------------------------
# content panels
# ----------------------------------------------------------------------------
def prologue():
    paras = [
        "«I use precisescope as my name (\u02f6\u02c6\u15d7\u02c6\u02f5).",
        "Why do I use precisescope as my name? idk myself, it's just the name on my Proton Mail.",
        "I make anything that feels like doing instead of normal stuff and I spend an awfully "
        "long amount of time doing something to not do another thing.",
        "Mostly interested in building anything I can think of in software without making it "
        "unnecessarily complicated.»",
    ]
    rows = []
    for i, p in enumerate(paras):
        if i:
            rows.append(("gap", 10))
        for line in textwrap.wrap(p, 54):
            rows.append(("text", line, M["subtext1"]))
    panel("prologue.svg", "PROLOGUE", M["lavender"], rows, index="00")


def status():
    panel("status.svg", "STATUS", M["green"], [
        ("bars", "HP", 12, 12, "???/???"),
        ("bars", "MP", 12, 12, "???/???"),
        ("bars", "XP", 6, 12, "UNKNOWN"),
        ("divider",),
        ("text", "Still figuring things out.", M["subtext0"]),
    ], index="01")


def skills():
    panel("skills.svg", "SKILLS", M["blue"], [
        ("bars", "C", 4, 5, "systems"),
        ("bars", "SHELL", 5, 5, "daily"),
        ("bars", "PYTHON", 3, 5, "sometimes"),
        ("bars", "LINUX", 5, 5, "home"),
        ("bars", "NEOVIM", 4, 5, "editor"),
        ("bars", "GIT", 4, 5, "versioned"),
    ], index="02")


def quest():
    items = [
        ("01", "Linux & ecosystem"),
        ("02", "Terminal apps & TUIs"),
        ("03", "Android / Termux"),
        ("04", "C & shell scripting"),
        ("05", "Python"),
        ("06", "UI & desktop ricing"),
        ("07", "Open source"),
    ]
    panel("quest.svg", "QUEST LOG", M["peach"], [("quest", n, s) for n, s in items], index="03")


def equipment():
    panel("equipment.svg", "EQUIPMENT", M["teal"], [
        ("kv", "OS", "Arch Linux"),
        ("kv", "SHELL", "zsh + powerlevel10k"),
        ("kv", "EDITOR", "Neovim + NvChad"),
        ("kv", "TERMINAL", "Termux"),
        ("kv", "WM", "Wayland"),
        ("kv", "VCS", "git · GitHub"),
        ("kv", "CODE", "C · Shell · Python"),
    ], index="04")


def effects():
    panel("effects.svg", "STATUS EFFECTS", M["pink"], [
        ("marker", "▲", M["green"], "reads documentation"),
        ("marker", "▲", M["green"], "builds from scratch"),
        ("marker", "▲", M["green"], "open-source enjoyer"),
        ("marker", "▼", M["red"], "tweaks pixels for hours"),
        ("marker", "▼", M["red"], "unfinished side projects"),
        ("marker", "▼", M["red"], "\"i could write that\" (no)"),
    ], index="05")


def save():
    panel("save.svg", "SAVE FILE", M["yellow"], [
        ("kv", "PLAYER", "precisescope"),
        ("kv", "SLOT", "01"),
        ("kv", "STATUS", "COMPLETE"),
        ("kv", "NEXT", "UNKNOWN"),
        ("divider",),
        ("text", "▶ CONTINUE", M["yellow"]),
        ("text", "  NEW GAME+", M["overlay1"]),
    ], index="06")


def main():
    banner()
    flavors()
    player_card()
    prologue()
    status()
    skills()
    quest()
    equipment()
    effects()
    save()


if __name__ == "__main__":
    main()
