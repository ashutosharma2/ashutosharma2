"""Shared drawing helpers: colours, embedded fonts and the rounded card."""
import base64
import io
from html import escape
from pathlib import Path

FONTS = Path(__file__).resolve().parent.parent / "fonts"

THEMES = {
    "dark": {"card": "#0b0b0d", "edge": "#26262c", "chip": "#17171b", "ink": "#f5f5f6", "soft": "#b4b4bd",
             "muted": "#7d7d88", "green": "#4ade80", "pill": "#0f2417", "dot": "#1d1d22", "quiet": "#1f3a29"},
    "light": {"card": "#ffffff", "edge": "#d9dce1", "chip": "#f3f4f6", "ink": "#111114", "soft": "#45454e",
              "muted": "#70707b", "green": "#15803d", "pill": "#e7f7ed", "dot": "#e9ebee", "quiet": "#cfe9d8"},
}
CLASSES = {"d": "Gloock", "m": "JetBrainsMono", "b": "InstrumentSans", "t": "InstrumentSansBold"}
FALLBACK = {
    "Gloock": "Georgia, serif",
    "JetBrainsMono": "ui-monospace, Menlo, monospace",
    "InstrumentSans": "'Helvetica Neue', Arial, sans-serif",
    "InstrumentSansBold": "'Helvetica Neue', Arial, sans-serif",
}


def font_css(text_by_class, trim):
    """Embed the fonts a drawing uses. `trim` keeps only the letters it needs (wants fonttools)."""
    css = []
    for cls, text in sorted(text_by_class.items()):
        name = CLASSES[cls]
        data = (FONTS / f"{name}.woff2").read_bytes()
        if trim:
            from fontTools import subset
            from fontTools.ttLib import TTFont
            font = TTFont(io.BytesIO(data), recalcTimestamp=False)
            options = subset.Options()
            options.flavor = "woff2"
            tool = subset.Subsetter(options)
            tool.populate(text=text + " ")
            tool.subset(font)
            out = io.BytesIO()
            font.flavor = "woff2"
            font.save(out)
            data = out.getvalue()
        css.append(f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,"
                   f"{base64.b64encode(data).decode()}) format('woff2')}}"
                   f".{cls}{{font-family:{name},{FALLBACK[name]}}}")
    return "".join(css)


class Drawing:
    """Collects shapes and remembers which letters each font needs."""

    def __init__(self, width, height, title):
        self.width, self.height, self.title = width, height, title
        self.parts, self.css, self.used = [], [], {}

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, value, cls, size, fill, **attrs):
        self.used[cls] = self.used.get(cls, "") + str(value)
        extra = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in attrs.items())
        self.add(f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}"{extra}>{escape(str(value))}</text>')

    def save(self, path, trim=True):
        style = font_css(self.used, trim) + "".join(self.css)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}" role="img"><title>{escape(self.title)}</title>'
            f'<style>{style}</style>{"".join(self.parts)}</svg>\n', encoding="utf-8")


def rounded(d, t, width, height, radius=14):
    d.add(f'<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="{radius}" '
          f'fill="{t["card"]}" stroke="{t["edge"]}" stroke-width="1.5"/>')


_widths = {}


def width(value, cls, size, spacing=0):
    """Width of a piece of text in pixels (wants fonttools)."""
    name = CLASSES[cls]
    if name not in _widths:
        from fontTools.ttLib import TTFont
        font = TTFont(FONTS / f"{name}.woff2")
        _widths[name] = (font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm)
    cmap, hmtx, em = _widths[name]
    return sum(hmtx[cmap[ord(c)]][0] for c in str(value)) / em * size + spacing * len(str(value))


def wrap(value, cls, size, limit):
    lines, line = [], ""
    for word in value.split():
        trial = f"{line} {word}".strip()
        if line and width(trial, cls, size) > limit:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def chips(d, t, x, y, labels, size=11, height=23):
    for label in labels:
        w = width(label, "m", size) + 18
        d.add(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{height}" rx="5" fill="{t["chip"]}" stroke="{t["edge"]}"/>')
        d.text(f"{x + 9:.1f}", y + height / 2 + size * .36, label, "m", size, t["soft"])
        x += w + 7
    return x


def arrow(d, x, y, colour, size=8):
    d.add(f'<path d="M{x} {y}l{size} {-size}m{-size * .85} 0h{size * .85}v{size * .85}" fill="none" '
          f'stroke="{colour}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
