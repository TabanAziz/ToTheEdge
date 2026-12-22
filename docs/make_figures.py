"""Draw the README figures. The curve is a sketch, the bars come from evals/results/summary.json."""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT = "font-family=\"system-ui, -apple-system, 'Segoe UI', sans-serif\""
THEMES = {
    "light": dict(bg="#fcfcfb", ink="#0b0b0b", soft="#52514e", line="#c3c2b7", grid="#e1e0d9",
                  grey="#a8a79f", accent="#b67700", wash="#e9e8e2"),
    "dark": dict(bg="#1a1a19", ink="#ffffff", soft="#c3c2b7", line="#52514e", grid="#33332f",
                 grey="#7d7c75", accent="#ffd21f", wash="#2b2b28"),
}


def curve(c):
    left, right, base = 40, 860, 292

    def y(x):
        main = 200 * math.exp(-((x - 270) / 78) ** 2 / 2)
        second = 92 * math.exp(-((x - 530) / 42) ** 2 / 2)
        return base - main - second

    points = " ".join(f"{x},{y(x):.1f}" for x in range(left, right + 1, 4))
    dots = [(722, 272, 5), (758, 262, 5), (790, 276, 7), (826, 266, 5)]
    marks = "".join(f'<circle cx="{x}" cy="{cy}" r="{r}" fill="{c["accent"]}" stroke="{c["bg"]}" stroke-width="2"/>'
                    for x, cy, r in dots)
    text = lambda x, ty, s, size=15, fill="ink", weight=400: (
        f'<text x="{x}" y="{ty}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="{c[fill]}">{s}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 380" role="img" {FONT}
 aria-label="Sketch: a tall peak for the plain question, a smaller second peak for requests to be original, and ideas past both at the edge">
<rect width="900" height="380" rx="12" fill="{c["bg"]}"/>
<polygon points="{left},{base} {points} {right},{base}" fill="{c["wash"]}"/>
<polyline points="{points}" fill="none" stroke="{c["grey"]}" stroke-width="2.5" stroke-linejoin="round"/>
<line x1="{left}" y1="{base}" x2="{right}" y2="{base}" stroke="{c["line"]}"/>
{marks}
{text(270, 52, "The first middle", 18, weight=600)}{text(270, 74, "“Give me an idea”", 14, "soft")}
{text(530, 152, "The second middle", 18, weight=600)}{text(530, 174, "“Make it really original”", 14, "soft")}
{text(776, 214, "The edge", 18, weight=600)}{text(776, 236, "where the skill goes", 14, "soft")}
{text(270, 320, "newsletter, meal kits", 14, "soft")}{text(530, 320, "tide clocks, lighthouses,", 14, "soft")}
{text(530, 339, "grandparents' memories", 14, "soft")}{text(776, 320, "a rabbit on standby", 14, "soft")}
{text(776, 339, "as backup rooster", 14, "soft")}
{text(450, 366, "Sketch, not measured data", 12, "soft")}
</svg>
'''


def bars(c, title, subtitle, rows, note):
    """Horizontal bars with intervals. rows: (label, mean, low, high, highlighted)."""
    left, width, top, step = 250, 560, 92, 46
    height = top + step * len(rows) + 62
    x = lambda v: left + width * v * 2  # the axis ends at 50%
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" role="img" {FONT} aria-label="{title}">',
           f'<rect width="900" height="{height}" rx="12" fill="{c["bg"]}"/>',
           f'<text x="28" y="38" font-size="18" font-weight="600" fill="{c["ink"]}">{title}</text>',
           f'<text x="28" y="61" font-size="14" fill="{c["soft"]}">{subtitle}</text>']
    bottom = top + step * len(rows)
    for tick in (0, .1, .2, .3, .4, .5):
        out.append(f'<line x1="{x(tick)}" y1="{top - 8}" x2="{x(tick)}" y2="{bottom}" stroke="{c["grid"]}"/>'
                   f'<text x="{x(tick)}" y="{bottom + 18}" font-size="12" text-anchor="middle" fill="{c["soft"]}">{tick:.0%}</text>')
    for n, (label, mean, low, high, hot) in enumerate(rows):
        y, w = top + n * step + 6, max(x(mean) - left, 4)
        r = min(4, w / 2)
        out.append(f'<text x="{left - 14}" y="{y + 17}" font-size="14" text-anchor="end" fill="{c["ink"]}">{label}</text>'
                   f'<path d="M{left},{y} h{w - r:.1f} q{r},0 {r},{r} v{24 - 2 * r} q0,{r} -{r},{r} h-{w - r:.1f} z" '
                   f'fill="{c["accent"] if hot else c["grey"]}"/>'
                   f'<path d="M{x(low):.1f},{y + 12} H{x(high):.1f} M{x(low):.1f},{y + 7} v10 M{x(high):.1f},{y + 7} v10" '
                   f'stroke="{c["ink"]}" stroke-width="1.5" fill="none"/>'
                   f'<text x="{x(max(high, mean)) + 10:.1f}" y="{y + 17}" font-size="14" font-weight="600" fill="{c["ink"]}">{mean:.0%}</text>')
    out.append(f'<text x="28" y="{height - 14}" font-size="12" fill="{c["soft"]}">{note}</text></svg>\n')
    return "\n".join(out)


def main():
    summary = HERE.parent / "evals" / "results" / "summary.json"
    for theme, colors in THEMES.items():
        (HERE / f"two-middles-{theme}.svg").write_text(curve(colors), encoding="utf-8", newline="\n")
        if not summary.exists():
            print("no summary.json yet, skipped the chart", file=sys.stderr)
            continue
        data = json.loads(summary.read_text(encoding="utf-8"))
        names = {"plain": "Plain prompt", "vs": "Verbalized Sampling", "nodraw": "Skill without the draw", "skill": "ToTheEdge"}
        found = {r["arm"]: r for r in data["collision"] if r["model"] == "all" and r["pool"] == "plain"}
        rows = [(names[a], found[a]["mean"], found[a]["low"], found[a]["high"], a == "skill") for a in names if a in found]
        n = sum(found[a]["n"] for a in found)
        tasks, models = data["tasks"], len({k.split("|")[0] for k in data["runs"]})
        chart = bars(colors, "How often another run already had the idea", "Share of ideas that match a plain-prompt answer. Lower is better.",
                     rows, f"{n} ideas, {tasks} tasks, {models} models. Lines are 95% bootstrap intervals over tasks.")
        (HERE / f"collision-{theme}.svg").write_text(chart, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
