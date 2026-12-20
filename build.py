#!/usr/bin/env python3
"""Turn progress.json into progress.svg and refresh the figures in README.md.

Run it in this folder after copying in a new progress.json:

    python build.py

It uses only the Python standard library, reads only progress.json, and never
touches the network. Everything it writes is numbers and dates.
"""
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
PAPER, INK, SOFT, RULE = "#E8EDF1", "#14202B", "#51616F", "#C3CED8"
EXACT, TODO = "#1D4ED8", "#CDD7E0"
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def n(x):
    return f"{int(x):,}"


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def svg(d):
    pct = 100 * d["exact_bytes"] / d["first_party_bytes"]
    W, pad, cols, rows, gap = 800, 28, 40, 10, 2
    cell = (W - 2 * pad - gap * (cols - 1)) / cols
    map_top = 96
    map_h = rows * cell + (rows - 1) * gap
    stats_top = map_top + map_h + 44
    chart_top = stats_top + 64
    chart_h = 120
    H = chart_top + chart_h + 44
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" '
         f'role="img" aria-label="{pct:.1f} percent of the game\'s own code matched byte for byte">',
         f'<rect width="{W}" height="{H:.0f}" rx="10" fill="{PAPER}"/>',
         f'<text x="{pad}" y="62" font-family="{SERIF}" font-size="38" fill="{INK}">'
         f'{pct:.1f}% matched, byte for byte</text>']

    slices = d.get("map") if isinstance(d.get("map"), list) and len(d["map"]) == cols * rows else None
    filled = pct / 100 * cols * rows
    for i in range(cols * rows):
        x = pad + (i % cols) * (cell + gap)
        y = map_top + (i // cols) * (cell + gap)
        o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell:.2f}" height="{cell:.2f}" fill="{TODO}"/>')
        if slices:
            f = max(0.0, min(1.0, float(slices[i])))
            if f > 0:
                o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell:.2f}" height="{cell:.2f}" '
                         f'fill="{EXACT}" opacity="{max(0.12, f):.2f}"/>')
        else:
            f = max(0.0, min(1.0, filled - i))
            if f > 0:
                o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell * f:.2f}" height="{cell:.2f}" fill="{EXACT}"/>')

    stats = [(n(d["exact_functions"]), "functions matched exactly"),
             (n(d["exact_bytes"]), f"of {n(d['first_party_bytes'])} bytes"),
             (n(d["equivalent_functions"]), "reviewed as equivalent, not counted")]
    colw = (W - 2 * pad) / 3
    for i, (big, small) in enumerate(stats):
        x = pad + i * colw
        o.append(f'<text x="{x:.0f}" y="{stats_top:.0f}" font-family="{SERIF}" font-size="26" fill="{INK}">{big}</text>')
        o.append(f'<text x="{x:.0f}" y="{stats_top + 22:.0f}" font-family="{SANS}" font-size="13" fill="{SOFT}">{small}</text>')

    # History, on a full 0 to 100 percent scale.
    L, R = pad + 36, W - pad
    for v in (0, 50, 100):
        y = chart_top + chart_h * (1 - v / 100)
        o.append(f'<line x1="{L}" x2="{R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{RULE}"/>')
        o.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end" font-family="{SANS}" font-size="12" fill="{SOFT}">{v}%</text>')
    h = d.get("history") or []
    if len(h) > 1:
        t = [date.fromisoformat(p[0]).toordinal() for p in h]
        span = max(1, t[-1] - t[0])
        pts = [(L + (R - L) * (ti - t[0]) / span, chart_top + chart_h * (1 - p[1] / 100)) for ti, p in zip(t, h)]
        o.append(f'<polyline fill="none" stroke="{EXACT}" stroke-width="2.5" stroke-linejoin="round" '
                 f'stroke-linecap="round" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>')
        o.append(f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="4.5" fill="{EXACT}"/>')
        o.append(f'<text x="{L}" y="{chart_top + chart_h + 20:.0f}" font-family="{SANS}" font-size="12" fill="{SOFT}">{h[0][0]}</text>')
        o.append(f'<text x="{R}" y="{chart_top + chart_h + 20:.0f}" text-anchor="end" font-family="{SANS}" font-size="12" fill="{SOFT}">{h[-1][0]}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def figures(d):
    pct = 100 * d["exact_bytes"] / d["first_party_bytes"]
    lines = [f"**{pct:.1f}%** of the game's own code matches the original byte for byte, "
             f"as of {long_date(d['as_of'])}.", "",
             "| | |", "|---|---|",
             f"| Functions matched exactly | {n(d['exact_functions'])} |",
             f"| Bytes matched | {n(d['exact_bytes'])} of {n(d['first_party_bytes'])} |",
             f"| Functions reviewed as equivalent that don't match yet (not counted) | {n(d['equivalent_functions'])} |"]
    c = d.get("checks") or {}
    if c.get("recordings"):
        lines.append(f"| Recorded play sessions replayed identically at the last update | "
                     f"{c['recordings']} ({n(c['frames'])} frames) |")
    mods = d.get("modules") or []
    if mods:
        lines += ["", "| Part of the game | Matched | Bytes |", "|---|---|---|"]
        for m in mods:
            p = 100 * m["exact_bytes"] / m["total_bytes"] if m["total_bytes"] else 0
            lines.append(f"| {m['name']} | {p:.1f}% | {n(m['exact_bytes'])} of {n(m['total_bytes'])} |")
    return "\n".join(lines)


def badges(d):
    """A row of shields.io badges. The figure is written into the badge's address, so nothing is fetched from this repo."""
    pct = 100 * d["exact_bytes"] / d["first_party_bytes"]
    colour = "b31b1b" if pct < 50 else "c9a227" if pct < 90 else "2e7d32"

    def badge(label, message, colour, alt, extra=""):
        esc = lambda t: quote(t.replace("-", "--").replace("_", "__"), safe="")
        return f"![{alt}](https://img.shields.io/badge/{esc(label)}-{esc(message)}-{colour}{extra})"

    return " ".join([
        badge("language", "C++", "00599C", "Language: C++", "?logo=cplusplus"),
        badge("compiler", "MSVC 7.1 (13.10.3077)", "5C2D91", "Compiler: MSVC 7.1"),
        badge("target", "PC", "b31b1b", "Target: PC"),
        badge("Deus Ex: Invisible War decomp", f"{pct:.1f}% of the code", colour,
              f"{pct:.1f}% of the code matched"),
    ])


def main():
    d = json.loads((HERE / "progress.json").read_text(encoding="utf-8"))
    (HERE / "progress.svg").write_text(svg(d), encoding="utf-8", newline="\n")
    readme = HERE / "README.md"
    text = readme.read_text(encoding="utf-8")
    block = f"<!-- figures:start -->\n{figures(d)}\n<!-- figures:end -->"
    new, count = re.subn(r"<!-- figures:start -->.*?<!-- figures:end -->", lambda _: block, text, flags=re.S)
    if count != 1:
        raise SystemExit("README.md must contain exactly one figures:start / figures:end block")
    row = f"<!-- badges:start -->\n{badges(d)}\n<!-- badges:end -->"
    new, count = re.subn(r"<!-- badges:start -->.*?<!-- badges:end -->", lambda _: row, new, flags=re.S)
    if count == 0:      # first run: put the row under the title
        new, count = re.subn(r"\A(# [^\n]*\n)", lambda m: m.group(1) + "\n" + row + "\n", new)
        if count != 1:
            raise SystemExit("README.md must start with a '# Title' line")
    elif count != 1:
        raise SystemExit("README.md must contain at most one badges:start / badges:end block")
    readme.write_text(new, encoding="utf-8", newline="\n")
    pct = 100 * d["exact_bytes"] / d["first_party_bytes"]
    print(f"progress.svg and README.md updated: {pct:.2f}% as of {d['as_of']}")


if __name__ == "__main__":
    main()
