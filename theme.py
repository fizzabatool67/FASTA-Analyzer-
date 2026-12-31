"""theme.py - everything about LOOKS: the 8 colour themes and small HTML pieces.

No biology here. app.py asks this file for CSS/HTML strings, charts.py for colours.

How theming works:
  assets/style.css never names a colour. It only uses CSS variables such as
  var(--accent). theme_css() fills those variables with the chosen theme's colours.
"""

import math
from html import escape
from pathlib import Path

STYLE_PATH = Path(__file__).parent / "assets" / "style.css"

# ---------------------------------------------------------------- the 8 themes
# Light and Dark first. The other six are named after real laboratory dyes and media.
#   bg = page, card = panels, stage = the dark window behind the DNA helix,
#   accent = buttons and highlights, on_accent = text on top of accent.
THEMES = {
    "light": {
        "label": "Light", "kind": "light", "bg": "#f1f6f3", "card": "#ffffff",
        "text": "#14241d", "muted": "#4f6259", "border": "#d3dfd9", "accent": "#0b6e4f",
        "on_accent": "#ffffff", "soft": "#dff0e8", "warn": "#fbeecb", "stage": "#0a3328"},
    "dark": {
        "label": "Dark", "kind": "dark", "bg": "#0e1614", "card": "#16211e",
        "text": "#e6efeb", "muted": "#9bb0a8", "border": "#2b3b36", "accent": "#4fd6a0",
        "on_accent": "#06251a", "soft": "#17382c", "warn": "#43330f", "stage": "#070d0b"},
    "methylene": {
        "label": "Methylene Blue", "kind": "light", "bg": "#edf3fc", "card": "#ffffff",
        "text": "#111f3a", "muted": "#4c5d7d", "border": "#ccd9ee", "accent": "#1d4fc4",
        "on_accent": "#ffffff", "soft": "#dce7fb", "warn": "#fbeecb", "stage": "#0c1f52"},
    "gfp": {
        "label": "GFP Glow", "kind": "dark", "bg": "#0b0f08", "card": "#151b10",
        "text": "#ecf3e2", "muted": "#a5b394", "border": "#2f3a24", "accent": "#a8ee3f",
        "on_accent": "#172602", "soft": "#273a10", "warn": "#43330f", "stage": "#050803"},
    "safranin": {
        "label": "Safranin Rose", "kind": "light", "bg": "#fdf0f3", "card": "#ffffff",
        "text": "#33121d", "muted": "#7a4e5c", "border": "#f0d0d9", "accent": "#bd1f55",
        "on_accent": "#ffffff", "soft": "#fbdde6", "warn": "#fbeecb", "stage": "#470e24"},
    "violet": {
        "label": "Crystal Violet", "kind": "dark", "bg": "#15112a", "card": "#1f1a3b",
        "text": "#ece9fb", "muted": "#aea6d3", "border": "#372f5e", "accent": "#b7a0ff",
        "on_accent": "#1b1145", "soft": "#342a66", "warn": "#4a3710", "stage": "#0c091c"},
    "agar": {
        "label": "Nutrient Agar", "kind": "light", "bg": "#faf1c8", "card": "#fffbe8",
        "text": "#322305", "muted": "#6d5a2b", "border": "#e6d797", "accent": "#8a4b08",
        "on_accent": "#ffffff", "soft": "#f6e29c", "warn": "#f9d9a8", "stage": "#3b2204"},
    "gel": {
        "label": "Gel under UV", "kind": "dark", "bg": "#170d22", "card": "#231433",
        "text": "#f6eaf3", "muted": "#bda3bd", "border": "#412753", "accent": "#ff9448",
        "on_accent": "#331400", "soft": "#4b2325", "warn": "#4f3a0c", "stage": "#0c0514"},
}
DEFAULT_THEME = "light"

# ---------------------------------------------------------------- nucleotide colours
# Standard sequencing colours (A green, T red, G gold, C blue). The shades were checked with
# a colour-blindness test, and each base also has its own hatch pattern in the charts.
BASE_FILLS = {"light": {"A": "#1fa37a", "T": "#b3261e", "G": "#bd8600", "C": "#2b62b0"},
              "dark": {"A": "#2fb58a", "T": "#cf4436", "G": "#b98a12", "C": "#4a86d8"}}
# Letters are thin, so they need stronger contrast than bars.
BASE_INKS = {"light": {"A": "#0f6f52", "T": "#b3261e", "G": "#7d5800", "C": "#2b62b0"},
             "dark": {"A": "#5fd3ab", "T": "#ff9485", "G": "#e3b341", "C": "#8dbbf8"}}
BASE_HATCHES = {"A": "", "T": "//", "G": "xx", "C": ".."}

# ---------------------------------------------------------------- DNA helix settings
HELIX_SECONDS = 9                 # time for one full turn
HELIX_TWIST = 10.5                # base pairs per turn (the real number for B-DNA!)
HELIX_STEPS = 24                  # how many points of the circle the animation visits
DEFAULT_STRANDS = ("ATGGCGTACGTTAGCCTGAATTCGCATCGGATATAAACGTGCCA",
                   "TACCGCATGCAATCGGACTTAAGCGTAGCCTATATTTGCACGGT")

# ---------------------------------------------------------------- sequence boxes
MAX_COLOURED = 3000               # longer sequences are shown in one colour (faster)
MAX_DUPLEX = 1200                 # base pairs drawn in the double-strand view
GROUP = 10                        # letters per block
LETTER_CLASSES = {"dna": {"A": "bA", "T": "bT", "G": "bG", "C": "bC"},
                  "rna": {"A": "bA", "U": "bT", "G": "bG", "C": "bC"},
                  "protein": {"M": "bA", "*": "bT"}}


# ---------------------------------------------------------------- CSS
def helix_keyframes():
    """CSS animation that moves a bead around a circle: y = -cos(angle), z = -sin(angle)."""
    frames = []
    for step in range(HELIX_STEPS + 1):
        angle = 2 * math.pi * step / HELIX_STEPS
        y, z = -math.cos(angle), -math.sin(angle)        # z = +1 is nearest to the viewer
        frames.append(f"{step / HELIX_STEPS * 100:.2f}% {{ transform: "
                      f"translate3d(0, calc(var(--r) * {y:.3f}), calc(var(--r) * {z:.3f})) "
                      f"rotate(var(--upright)) scale({1 + 0.25 * z:.3f}); "
                      f"opacity: {0.68 + 0.32 * z:.3f}; }}")
    return "@keyframes orbit { " + " ".join(frames) + " }"


def base_css():
    """The style sheet that is the same for every theme."""
    return "<style>" + STYLE_PATH.read_text(encoding="utf-8") + helix_keyframes() + "</style>"


def theme_css(theme_name):
    """The chosen theme's colours as CSS variables, e.g. --accent: #0b6e4f;"""
    theme = THEMES[theme_name]
    variables = {name.replace("_", "-"): value for name, value in theme.items()
                 if name not in ("label", "kind")}
    for base, color in BASE_FILLS[theme["kind"]].items():
        variables["fill-" + base] = color
    for base, color in BASE_INKS[theme["kind"]].items():
        variables["ink-" + base] = color
    lines = [f"--{name}: {value};" for name, value in variables.items()]
    return f"<style>:root {{ color-scheme: {theme['kind']}; {' '.join(lines)} }}</style>"


def swatch_css(current):
    """Paint every button of the theme picker in the colours of its own theme."""
    rules = []
    for name, theme in THEMES.items():
        rules.append(f".st-key-theme_{name} button {{ --s-bg: {theme['bg']}; "
                     f"--s-accent: {theme['accent']}; --s-stage: {theme['stage']}; }}")
    rules.append(f".st-key-theme_{current} button {{ border-color: var(--accent) !important; "
                 "box-shadow: 0 0 0 1px var(--accent); }")
    return "<style>" + " ".join(rules) + "</style>"


# ---------------------------------------------------------------- chart colours
def chart_palette(theme_name):
    """Colours for charts.py, taken from the same theme as the page."""
    theme = THEMES[theme_name]
    fills = BASE_FILLS[theme["kind"]]
    return {"bg": theme["card"], "text": theme["text"], "muted": theme["muted"],
            "grid": theme["border"], "bar": theme["accent"], "strip": theme["soft"],
            "start": fills["A"], "stop": fills["T"], "bases": fills}


# ---------------------------------------------------------------- logo
def strand_points(center, amplitude, phase, top, bottom):
    """Points of one wavy DNA strand, as 'x,y x,y ...' text for an SVG polyline."""
    points = []
    for y in range(top, bottom + 1, 2):
        x = center + amplitude * math.sin((y - top) / 7 + phase)
        points.append(f"{x:.1f},{y}")
    return " ".join(points)


def logo_svg(size):
    """App logo: two DNA strands with base pairs, in the accent colour of the theme."""
    rungs = ""
    for y in range(14, 52, 6):                          # base-pair lines between the strands
        x = 12 * math.sin((y - 10) / 7)
        rungs += f'<line x1="{32 - x:.1f}" y1="{y}" x2="{32 + x:.1f}" y2="{y}" class="logo-rung"/>'
    return (f'<svg class="logo" viewBox="0 0 64 64" width="{size}" height="{size}" aria-hidden="true">'
            f'<rect width="64" height="64" rx="16"/>{rungs}'
            f'<polyline points="{strand_points(32, 12, 0, 10, 54)}" class="logo-front"/>'
            f'<polyline points="{strand_points(32, -12, 0, 10, 54)}" class="logo-back"/></svg>')


# ---------------------------------------------------------------- the 3D DNA helix
def helix_rung(number, top_base, bottom_base):
    """One base pair: a bar plus a lettered bead at each end, circling each other."""
    delay = -number * HELIX_SECONDS / HELIX_TWIST        # each rung is turned a bit further
    opposite = delay - HELIX_SECONDS / 2                 # the partner bead is half a turn away
    return (f'<div class="rung"><div class="bar b{top_base}-b{bottom_base}" '
            f'style="animation-delay:{delay:.2f}s"></div>'
            f'<span class="bead f{top_base}" style="animation-delay:{delay:.2f}s">{top_base}</span>'
            f'<span class="bead f{bottom_base}" style="animation-delay:{opposite:.2f}s">{bottom_base}</span></div>')


def helix_html(strand, partner):
    """A turning double helix that spells out two real DNA strands."""
    rungs = [helix_rung(number, pair[0], pair[1]) for number, pair in enumerate(zip(strand, partner))]
    return (f'<div class="helix" style="--turn:{HELIX_SECONDS}s" aria-hidden="true">'
            + "".join(rungs) + "</div>")


def helix_window_html(strand, partner, caption):
    """The helix inside its dark window, with a caption saying which DNA it shows."""
    return (f'<div class="helix-window">{helix_html(strand, partner)}'
            f'<p class="helix-caption">{escape(caption)}</p></div>')


# ---------------------------------------------------------------- page pieces
def login_stage_html():
    """Left half of the login page: a big tilted helix and the app title."""
    return ('<div class="login-stage">' + helix_html(*DEFAULT_STRANDS) +
            '<div class="login-words"><h1>FASTA Sequence Analyzer</h1>'
            '<p>Read, compare and export DNA sequences.</p></div></div>')


def brand_html():
    """Logo and app name in the top bar."""
    return (f'<div class="brand">{logo_svg(44)}<div><h1>FASTA Sequence Analyzer</h1>'
            '<p>DNA processing, analysis and visualization</p></div></div>')


def status_html(kind, text):
    """A small rounded badge. kind = 'ok' or 'warn'."""
    return f'<span class="status status-{kind}">{escape(text)}</span>'


def file_line_html(file_name, count, badge):
    """File name, number of sequences and the validation badge."""
    return (f'<div class="file-line"><b>{escape(file_name)}</b>'
            f'<span>{count} sequence{"" if count == 1 else "s"}</span>{badge}</div>')


def figures_html(figures):
    """The row of big numbers on the Overview. figures = [(label, value), ...]"""
    cells = ""
    for number, (label, value) in enumerate(figures):
        cells += f'<div style="--i:{number}"><dt>{label}</dt><dd>{value}</dd></div>'
    return f'<dl class="figures">{cells}</dl>'


def sequence_card_html(result, number):
    """One Overview card: id, description, length and the composition bar."""
    top = (f'<header><b>{escape(result["id"])}</b><span>{result["length"]:,} bases</span></header>'
           f'<p>{escape(result["description"]) or "No description"}</p>')
    if not result["is_valid"]:
        bad = ", ".join(result["bad_characters"])
        reason = f"Contains {bad}" if bad else "Empty sequence"
        body = f'<div class="excluded">{escape(reason)}. Excluded from all calculations.</div>'
        return f'<article class="seq-card is-invalid" style="--i:{number}">{top}{body}</article>'
    parts = labels = ""
    for base, percent in result["percents"].items():
        parts += f'<span class="f{base}" style="flex-grow:{percent}" title="{base}: {percent}%"></span>'
        labels += f'<span><i class="dot f{base}"></i>{base} {percent:.0f}%</span>'
    return (f'<article class="seq-card" style="--i:{number}">{top}<div class="comp-bar">{parts}</div>'
            f'<div class="base-key">{labels}<strong>GC {result["gc_percent"]:.1f}%</strong></div></article>')


def sequence_cards_html(results):
    """All Overview cards in a grid."""
    cards = [sequence_card_html(result, number) for number, result in enumerate(results)]
    return '<div class="seq-cards">' + "".join(cards) + "</div>"


def legend_html(entries):
    """Small colour key. entries = [(css class, text), ...]"""
    items = "".join(f'<span><i class="dot {css}"></i>{text}</span>' for css, text in entries)
    return f'<div class="key">{items}</div>'


# ---------------------------------------------------------------- sequences
def sequence_box_html(text, kind="dna", covered=None):
    """A scrollable box with coloured letters in blocks of 10.

    kind is 'dna', 'rna' or 'protein'. covered is a list of True/False per letter:
    True means the letter belongs to a motif hit and gets highlighted.
    """
    classes = LETTER_CLASSES[kind]
    coloured = len(text) <= MAX_COLOURED
    pieces = []
    for index, letter in enumerate(text):
        if coloured and index % GROUP == 0:              # open a new numbered block
            pieces.append(f'<span class="ten" data-pos="{index + 1}">')
        names = [classes[letter]] if coloured and letter in classes else []
        if covered and covered[index]:
            names.append("hit")
        pieces.append(f'<i class="{" ".join(names)}">{letter}</i>' if names else letter)
        if coloured and (index % GROUP == GROUP - 1 or index == len(text) - 1):
            pieces.append("</span>")
    return '<div class="seq-box">' + ("".join(pieces) or "(too short for this frame)") + "</div>"


def duplex_html(strand, partner):
    """Double-strand view: each base sits right above the base it pairs with."""
    classes = LETTER_CLASSES["dna"]
    pieces = []
    for index in range(min(len(strand), MAX_DUPLEX)):
        if index % GROUP == 0:
            pieces.append(("</span>" if index else "") + f'<span class="ten" data-pos="{index + 1}">')
        top, bottom = strand[index], partner[index]
        pieces.append(f'<span class="pair"><i class="{classes[top]}">{top}</i>'
                      f'<i class="{classes[bottom]}">{bottom}</i></span>')
    return '<div class="seq-box duplex">' + "".join(pieces) + "</span></div>"
