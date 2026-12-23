"""Put the measured tables between the results markers in evals/README.md. Numbers come from evals/results/summary.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARMS = {"plain": "Plain prompt", "vs": "Verbalized Sampling prompt", "nodraw": "ToTheEdge without the draw", "skill": "ToTheEdge"}
MODELS = {"claude:sonnet": "Claude Sonnet 5.6", "claude:haiku": "Claude Haiku 5.5",
          "vibe:deepseek-v4.1 (vibe)": "DeepSeek V4.1 Flash"}


def main():
    data = json.loads((ROOT / "evals" / "results" / "summary.json").read_text(encoding="utf-8"))
    models = [m for m in MODELS if any(k.startswith(m + "|") for k in data["runs"])]
    match = {(r["pool"], r["model"], r["arm"]): r for r in data["collision"]}
    votes = {(r["model"], r["rival"], r["question"]): r for r in data["preference"]}
    out = [f"### Same idea as a plain answer", "", "| | All | " + " | ".join(MODELS[m] for m in models) + " | Same idea as another run of its own kind |",
           "|---|---|" + "---|" * (len(models) + 1)]
    for arm, name in ARMS.items():
        cells = [match["plain", "all", arm]]
        text = f"{cells[0]['mean']:.0%} ({cells[0]['low']:.0%} to {cells[0]['high']:.0%})"
        rest = [f"{match['plain', m, arm]['mean']:.0%}" for m in models] + [f"{match['own', 'all', arm]['mean']:.0%}"]
        bold = "**" if arm == "skill" else ""
        out.append(f"| {bold}{name}{bold} | " + " | ".join([f"{bold}{text}{bold}"] + rest) + " |")
    out += ["", "### Blind choice between two ideas", "", "How often the ToTheEdge idea was picked:", "",
            "| Against | Which one would you pursue? | Which one is less likely heard before? | Which one is more likely to work? |", "|---|---|---|---|"]
    for arm in ("plain", "vs", "nodraw"):
        cells = [votes["all", arm, q] for q in ("pursue", "surprising", "works")]
        out.append(f"| {ARMS[arm]} | " + " | ".join(f"{c['mean']:.0%} ({c['low']:.0%} to {c['high']:.0%})" for c in cells) + " |")
    readme = ROOT / "evals" / "README.md"
    text = readme.read_text(encoding="utf-8")
    start, end = "<!-- tables:start -->", "<!-- tables:end -->"
    head, tail = text.split(start)[0], text.split(end)[1]
    readme.write_text(f"{head}{start}\n" + "\n".join(out) + f"\n{end}{tail}", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
