"""Generates the animated typing header (header-dark.svg / header-light.svg).

Change LINES and run:  python assets/make_header.py
No dependencies, no external service.
"""
from html import escape
from pathlib import Path

LINES = [
    "Hello World! I am Batuhan",
    "Data Science @ TU Wien",
    "AI/ML & LLM Evaluation",
]
THEMES = {
    "dark": {"text": "#f0f6fc", "cursor": "#4493f8"},
    "light": {"text": "#1f2328", "cursor": "#0969da"},
}

W, H, SIZE = 800, 100, 42
CELL = 25          # width of one character
BASE = 64          # text baseline
TYPE, ERASE = 0.08, 0.035   # seconds per character
HOLD, GAP = 2.0, 0.4        # pause after typing / after erasing


def timeline():
    """Return (total, frames); a frame is (time, line index, visible chars)."""
    t, frames = 0.0, []
    for i, line in enumerate(LINES):
        for n in range(len(line) + 1):
            frames.append((t, i, n))
            t += TYPE
        t += HOLD
        for n in range(len(line) - 1, -1, -1):
            frames.append((t, i, n))
            t += ERASE
        t += GAP
    return t, frames


def animate(attr, points, total):
    """Discrete SMIL animation from (time, value) points, skipping repeats."""
    kept = []
    for t, v in points:
        if not kept or kept[-1][1] != v:
            kept.append((t, v))
    values = ";".join(f"{v:g}" for _, v in kept)
    times = ";".join(f"{t / total:.5f}".rstrip("0").rstrip(".") for t, _ in kept)
    return (f'<animate attributeName="{attr}" calcMode="discrete" dur="{total:.2f}s" '
            f'repeatCount="indefinite" values="{values}" keyTimes="{times}"/>')


def build(colors):
    total, frames = timeline()
    left = [(W - len(line) * CELL) / 2 for line in LINES]
    clips, texts = [], []
    for i, line in enumerate(LINES):
        points = [(t, n * CELL if k == i else 0) for t, k, n in frames]
        start = len(line) * CELL if i == 0 else 0
        clips.append(f'<clipPath id="c{i}"><rect x="{left[i]:g}" y="0" width="{start}" '
                     f'height="{H}">{animate("width", points, total)}</rect></clipPath>')
        # One x per character keeps the spacing identical in every font.
        xs = " ".join(f"{left[i] + (n + .5) * CELL:g}" for n in range(len(line)))
        texts.append(f'<g clip-path="url(#c{i})"><text x="{xs}" y="{BASE}">{escape(line)}</text></g>')
    cursor = animate("x", [(t, left[k] + n * CELL + 3) for t, k, n in frames], total)
    first = " ".join(f"{left[0] + (n + .5) * CELL:g}" for n in range(len(LINES[0])))
    label = escape(". ".join(LINES))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">
<style>
text{{font:600 {SIZE}px ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;fill:{colors["text"]};text-anchor:middle;white-space:pre}}
.still{{display:none}}
@media (prefers-reduced-motion:reduce){{.typing{{display:none}}.still{{display:inline}}}}
</style>
<defs>{"".join(clips)}</defs>
<g class="typing">
{chr(10).join(texts)}
<rect x="{left[0] + len(LINES[0]) * CELL + 3:g}" y="{BASE - 34}" width="3" height="42" fill="{colors["cursor"]}">{cursor}<animate attributeName="opacity" calcMode="discrete" dur="1s" repeatCount="indefinite" values="1;0" keyTimes="0;0.6"/></rect>
</g>
<text class="still" x="{first}" y="{BASE}">{escape(LINES[0])}</text>
</svg>
'''


if __name__ == "__main__":
    here = Path(__file__).parent
    for name, colors in THEMES.items():
        (here / f"header-{name}.svg").write_text(build(colors), encoding="utf-8", newline="\n")
