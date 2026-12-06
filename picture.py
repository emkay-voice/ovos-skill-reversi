# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The green board as it is: columns a-h and rows 1-8 written along the
edges, your black discs and Emkay's white, the last disc ringed in gold and
the discs it turned marked, and small dots where you can place. One plain
SVG - 800 x 500 lying, 480 x 960 standing."""
from xml.sax.saxutils import escape

from .engine import EMKAY, FILES, YOU, moves

BG = "#12161c"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"
FELT, LINE = "#1f7a4a", "#145a35"


def _disc(x, y, r, side):
    fill, rim = ("#1b1b1f", "#5a5a66") if side == YOU else ("#f6f4ee", "#b9b3a4")
    return (f'<circle cx="{x:.1f}" cy="{y + r * 0.12:.1f}" r="{r:.1f}" fill="#000" fill-opacity="0.35"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{rim}" stroke-width="{r * 0.1:.1f}"/>')


def board(g, x0, y0, size):
    cell = size / 8
    centre = lambda s: (x0 + (s % 8 + 0.5) * cell, y0 + (7 - s // 8 + 0.5) * cell)
    out = [f'<rect x="{x0 - 18}" y="{y0 - 18}" width="{size + 36}" height="{size + 36}" rx="10" fill="#0e3d24"/>',
           f'<rect x="{x0}" y="{y0}" width="{size}" height="{size}" fill="{FELT}"/>']
    for k in range(9):
        out.append(f'<line x1="{x0 + k * cell:.1f}" y1="{y0}" x2="{x0 + k * cell:.1f}" y2="{y0 + size}" stroke="{LINE}" stroke-width="2"/>')
        out.append(f'<line x1="{x0}" y1="{y0 + k * cell:.1f}" x2="{x0 + size}" y2="{y0 + k * cell:.1f}" stroke="{LINE}" stroke-width="2"/>')
    label = f'font-size="{max(11, cell * 0.24):.0f}" font-weight="bold" fill="#d6f0df" text-anchor="middle" {FONT}'
    for i in range(8):
        out.append(f'<text x="{x0 + (i + 0.5) * cell:.1f}" y="{y0 + size + 14:.1f}" {label}>{FILES[i]}</text>')
        out.append(f'<text x="{x0 - 9:.1f}" y="{y0 + (i + 0.5) * cell + 5:.1f}" {label}>{8 - i}</text>')
    for s, p in enumerate(g["board"]):
        if p != ".":
            x, y = centre(s)
            out.append(_disc(x, y, cell * 0.4, p))
    last = g.get("last")
    if last:
        x, y = centre(last["sq"])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.46:.1f}" fill="none" stroke="{GOLD}" stroke-width="3.5"/>')
        for t in last["turned"]:
            x, y = centre(t)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.09:.1f}" fill="{GOLD}"/>')
    if not g.get("over") and g.get("turn") == YOU:
        for s in moves(g["board"], YOU):
            x, y = centre(s)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.1:.1f}" fill="#0b2a19" fill-opacity="0.6"/>')
    return "".join(out)


def _player(g, side, x, y, w, name):
    return (_disc(x + 18, y, 16, side) +
            f'<text x="{x + 46}" y="{y + 8}" font-size="24" font-weight="bold" fill="#e9edf5" {FONT}>{escape(name)}</text>'
            f'<text x="{x + w}" y="{y + 9}" text-anchor="end" font-size="30" font-weight="bold" fill="#e9edf5" {FONT}>'
            f'{g["board"].count(side)}</text>')


def _banner(g, words, x, y, w):
    p = words.get("panel", {})
    if g.get("over"):
        text, colour = p.get(g["over"], ""), GOLD if g["over"] == "won" else "#e9edf5"
    else:
        text, colour = p.get("your_turn", ""), "#a9b7d0"
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-size="26" font-weight="bold" fill="{colour}" '
            f'{FONT}>{escape(text)}</text>')


def compose(g, words, title="REVERSI", portrait=False):
    p = words.get("panel", {})
    head = (f'<text x="{{x}}" y="{{y}}" text-anchor="{{a}}" font-size="34" font-weight="bold" letter-spacing="4" '
            f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
    if portrait:
        W, H = 480, 960
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=W / 2, y=58, a="middle"),
                 _player(g, EMKAY, 34, 130, W - 68, p.get("emkay", "Emkay")),
                 board(g, 40, 230, W - 80),
                 _player(g, YOU, 34, 760, W - 68, p.get("you", "You")),
                 _banner(g, words, 0, 900, W), "</svg>"]
    else:
        W, H = 800, 500
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', board(g, 36, 22, 436),
                 head.format(x=516, y=64, a="start"),
                 _player(g, EMKAY, 520, 150, 258, p.get("emkay", "Emkay")),
                 _player(g, YOU, 520, 290, 258, p.get("you", "You")),
                 _banner(g, words, 520, 452, 258), "</svg>"]
    return "".join(parts)
