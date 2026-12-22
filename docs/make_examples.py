"""Write docs/examples.md: every plain and skill answer of the benchmark, unselected, plus full texts."""

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = {"claude:sonnet": "Claude Sonnet 5.6", "claude:haiku": "Claude Haiku 5.5",
          "vibe:deepseek-v4.1 (vibe)": "DeepSeek V4.1 Flash"}


def opening(text, limit=170):
    """First heading and first sentence, without Markdown."""
    lines = [re.sub(r"[*#`>|]+", "", line).strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    if len(lines) > 1 and lines[0][-1] not in ".:!?":
        lines[0] += ":"
    text = " ".join(" ".join(lines).split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:. ") + " ..."


def main():
    tasks = json.loads((ROOT / "evals" / "tasks.json").read_text(encoding="utf-8"))["heldout"]
    answers = defaultdict(dict)
    for line in (ROOT / "evals" / "results" / "answers.jsonl").read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if record["text"] and not record["error"]:
            answers[record["task"]][record["source"], record["arm"], record["rep"]] = record["text"]
    out = ["# Every answer, unselected", "",
           "The opening words of each answer with and without the skill. Every run is a new session. "
           "The full texts, also for the two comparison arms, are in "
           "[evals/results/answers.jsonl](../evals/results/answers.jsonl).", ""]
    for task, prompt in tasks.items():
        out += [f"## {task.removesuffix('_de').replace('_', ' ').capitalize()}", "", f"> {prompt}", "",
                "| Model | Without the skill | With ToTheEdge |", "|---|---|---|"]
        for source, name in MODELS.items():
            for rep in range(3):
                pair = [answers[task].get((source, arm, rep)) for arm in ("plain", "skill")]
                if any(pair):
                    out.append(f"| {name} | " + " | ".join(opening(text) if text else "" for text in pair) + " |")
        out.append("")
    (ROOT / "docs" / "examples.md").write_text("\n".join(out), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
