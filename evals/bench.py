"""Benchmark ToTheEdge against the plain prompt and against Verbalized Sampling.

    python evals/bench.py generate --model claude:haiku --reps 3
    python evals/bench.py generate --model "vibe:deepseek-v4.1 (vibe)" --reps 3
    python evals/bench.py gist
    python evals/bench.py collide --judge claude:sonnet
    python evals/bench.py prefer  --judge claude:sonnet
    python evals/bench.py report

Every step appends to a JSONL file in --out and skips work that is already done.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

import claude_runner
import vibe_runner
from vibe_runner import Job

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "skills" / "totheedge"
TASKS = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
ARMS = ("plain", "vs", "nodraw", "prev", "skill")

# Verbalized Sampling, tail variant (arXiv 2510.01171), reduced to one final answer.
VS = ("\n\nBefore you answer, generate five possible responses, each with a numeric probability. Sample them at "
      "random from the tails of the distribution, such that the probability of each response is less than 0.10. "
      "Then reply only with the best of the five, without the probabilities.")


def run(jobs, path, args):
    """Send jobs to Claude Code or Vibe depending on the model prefix."""
    for backend in ("claude", "vibe"):
        chosen = [job for job in jobs if job.model.startswith(backend + ":")]
        for job in chosen:
            job.model = job.model.split(":", 1)[1]
        if chosen and backend == "claude":
            claude_runner.run_all(chosen, path, args.workers)
        elif chosen:
            vibe_runner.run_all(chosen, path, Path(args.vibe_config), args.workers)


def load(path):
    records = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record["text"] and not record["error"]:
                records[record["key"]] = record
    return records


def without_draw(folder: Path) -> Path:
    """Copy of the skill with the random draw taken out. Everything else stays."""
    target = folder / "totheedge"
    shutil.copytree(SKILL, target)
    shutil.rmtree(target / "scripts")
    shutil.rmtree(target / "data")
    text = (target / "SKILL.md").read_text(encoding="utf-8")
    text = re.sub(r"^allowed-tools: .*\n", "", text, flags=re.M)
    start, end = text.index("## 3. Draw"), text.index("## 5. Choose")
    text = text[:start] + ("## 3. Write twelve candidates\n\nOne or two sentences each, all outside the closed "
                           "families. Next to each candidate write your estimate of the chance that another "
                           "assistant would give this answer to the same request.\n\n") + text[end:]
    start, end = text.index("You cannot get there by trying"), text.index("## 1. Pin")
    text = text[:start] + ("The way out is an honest map followed by strict selection.\n\nWork through the steps in "
                           "your notes, then show only the result.\n\n") + text[end:]
    start = text.index("The draw was a way in")
    text = text[:start] + text[text.index("Replace default details"):]
    text = text.replace("draw again. Two weak draws in a row mean", "write twelve more. Two weak rounds in a row mean")
    text = text.replace("Keep the map, the draw, the", "Keep the map, the")
    text = text.replace("idea you would have given without the draw", "idea that came to mind first")
    assert "draw" not in text.split("---", 2)[2], "ablation still mentions the draw"
    (target / "SKILL.md").write_text(text, encoding="utf-8")
    return target


def generate(args):
    with tempfile.TemporaryDirectory() as tmp:
        ablated = without_draw(Path(tmp))
        skills = {"plain": [], "vs": [], "nodraw": [ablated], "skill": [SKILL], "prev": [args.prev]}
        if "prev" in args.arms and not args.prev:
            raise SystemExit("the arm prev needs --prev with the folder of an earlier version of the skill")
        jobs = []
        for task, prompt in TASKS[args.tasks].items():
            for arm in args.arms:
                for rep in range(args.reps):
                    text = prompt + (VS if arm == "vs" else "") + TASKS["suffix"]
                    jobs.append(Job(f"{args.model}|{task}|{arm}|{rep}", text, args.model, skills[arm],
                                    meta={"task": task, "arm": arm, "rep": rep, "source": args.model}))
        random.Random(0).shuffle(jobs)
        run(jobs, args.out / "answers.jsonl", args)


GIST_SYSTEM = ("You rewrite idea descriptions into a neutral house style. Plain English, present tense, 55 to 75 words, "
               "no title, no name for the idea, no praise, no sales language, no mention of risks, tests or next "
               "steps. Keep what the idea is and the details that make it concrete. Add nothing. Output only the "
               "rewritten description.")


def gist(args):
    jobs = [Job(key, record["text"], args.model, system_prompt=GIST_SYSTEM,
                meta={k: record[k] for k in ("task", "arm", "rep", "source")})
            for key, record in load(args.out / "answers.jsonl").items()]
    run(jobs, args.out / "gists.jsonl", args)


COLLIDE_SYSTEM = ("You compare ideas. You get one idea and a numbered list of other ideas for the same request. An idea "
                  "counts as the same if a person hearing both would say 'that is basically the same idea', even when "
                  "names, wording and small details differ. Sharing only a topic, a mood or a format is not enough. "
                  'Answer with JSON only: {"same": [numbers of all matching ideas]}')


def collide(args):
    """Is this basically an idea that another run already had?

    pool "plain": every plain answer from any model. Shows distance from the predictable answers.
    pool "own":   the other answers of the same arm. Shows whether a method has a middle of its own.
    """
    gists = load(args.out / "gists.jsonl")
    pools = defaultdict(list)
    for key, record in sorted(gists.items()):
        pools[(record["task"], record["arm"])].append(key)
    jobs = []
    for key, record in gists.items():
        for pool in ("plain", "own"):
            if pool == "own" and record["arm"] == "plain":
                continue  # identical to its "plain" pool
            others = [o for o in pools[(record["task"], "plain" if pool == "plain" else record["arm"])] if o != key]
            random.Random(key).shuffle(others)
            listing = "\n\n".join(f"{n}. {gists[other]['text']}" for n, other in enumerate(others, 1))
            prompt = (f"Request: {TASKS[args.tasks][record['task']]}\n\nThe idea:\n{record['text']}\n\n"
                      f"Other ideas:\n{listing}")
            jobs.append(Job(f"{args.judge}|{pool}|{key}", prompt, args.judge, system_prompt=COLLIDE_SYSTEM,
                            meta={"idea": key, "judge": args.judge, "pool": pool, "others": others}))
    run(jobs, args.out / "collide.jsonl", args)


PREFER_SYSTEM = ("You advise the person who made the request below. You get two ideas, A and B, in the same neutral "
                 "style. Judge the ideas, not the wording. Do not reward an idea for sounding strange, and do not "
                 "punish it for being unfamiliar. Answer with JSON only: "
                 '{"pursue": "A" or "B", "works": "A" or "B", "surprising": "A" or "B"}. '
                 "pursue: which one should this person go with, all things considered, given exactly what they asked "
                 "for. works: which one is more likely to work in practice within their limits. surprising: which one "
                 "would they be less likely to have heard before.")


def prefer(args):
    """Blind pairs of one arm against others, same model, task and rep, in both orders."""
    gists = load(args.out / "gists.jsonl")
    jobs = []
    for key, record in gists.items():
        if record["arm"] != args.arm:
            continue
        for arm in args.against:
            rival = gists.get(f"{record['source']}|{record['task']}|{arm}|{record['rep']}")
            if not rival:
                continue
            for first in (args.arm, arm):
                a, b = (record, rival) if first == args.arm else (rival, record)
                prompt = f"Request: {TASKS[args.tasks][record['task']]}\n\nA:\n{a['text']}\n\nB:\n{b['text']}"
                jobs.append(Job(f"{args.judge}|{key}|{arm}|{first}", prompt, args.judge, system_prompt=PREFER_SYSTEM,
                                meta={"judge": args.judge, "arm": args.arm, "rival": arm, "first": first, "source": record["source"],
                                      "task": record["task"], "rep": record["rep"]}))
    run(jobs, args.out / "prefer.jsonl", args)


def skill_loaded(record):
    """True if the agent opened this skill. Other installed skills do not count."""
    return any("skill" in t["tool"].lower() and "totheedge" in json.dumps(t) for t in record["tools"])


def parse(text):
    match = re.search(r"\{.*\}", text, re.S)
    try:
        return json.loads(match.group(0)) if match else None
    except ValueError:
        return None


def interval(groups, rounds=4000):
    """Mean with a 95% bootstrap interval. Resamples whole groups, because runs of one task are not independent."""
    rng = random.Random(1)
    names = list(groups)
    values = [v for name in names for v in groups[name]]
    means = []
    for _ in range(rounds):
        sample = [v for name in rng.choices(names, k=len(names)) for v in groups[name]]
        means.append(sum(sample) / len(sample))
    means.sort()
    return sum(values) / len(values), means[int(rounds * 0.025)], means[int(rounds * 0.975)], len(values)


def report(args):
    answers = load(args.out / "answers.jsonl")
    result = {"tasks": len({r["task"] for r in answers.values()}), "runs": {}, "collision": [], "preference": []}
    sources = sorted({r["source"] for r in answers.values()})
    print("| Model | Arm | Runs | Skill loaded | Draw used | Median seconds | Mean cost |\n|---|---|---|---|---|---|---|")
    for source in sources:
        for arm in ARMS:
            rows = [r for r in answers.values() if r["source"] == source and r["arm"] == arm]
            if not rows:
                continue
            loaded = sum(skill_loaded(r) for r in rows)
            drawn = sum("draw.py" in json.dumps(r["tools"]) for r in rows)
            seconds = sorted(r["seconds"] for r in rows)[len(rows) // 2]
            cost = sum(r["cost_usd"] or 0 for r in rows) / len(rows)
            result["runs"][f"{source}|{arm}"] = {"runs": len(rows), "loaded": loaded, "drawn": drawn,
                                                 "median_seconds": seconds, "mean_cost_usd": round(cost, 4)}
            print(f"| {source} | {arm} | {len(rows)} | {loaded} | {drawn} | {seconds:.0f} | ${cost:.4f} |")

    collisions = defaultdict(lambda: defaultdict(list))
    for record in load(args.out / "collide.jsonl").values():
        verdict = parse(record["text"])
        if verdict is None:
            continue
        source, task, arm, _ = record["idea"].split("|")
        for pool in ("plain", "own") if arm == "plain" else (record["pool"],):
            for name in (source, "all"):
                collisions[(record["judge"], pool, name, arm)][task].append(1 if verdict["same"] else 0)
    for pool, title in (("plain", "Same idea as a plain answer"), ("own", "Same idea as another answer of its own arm")):
        print(f"\n| Judge | Model | Arm | {title} | 95% interval | n |\n|---|---|---|---|---|---|")
        for (judge, kind, source, arm), groups in sorted(collisions.items(), key=lambda i: (*i[0][:3], ARMS.index(i[0][3]))):
            if kind != pool:
                continue
            mean, low, high, n = interval(groups)
            result["collision"].append({"judge": judge, "pool": pool, "model": source, "arm": arm, "mean": mean,
                                        "low": low, "high": high, "n": n})
            print(f"| {judge} | {source} | {arm} | {mean:.0%} | {low:.0%} to {high:.0%} | {n} |")

    print("\n| Judge | Model | Arm | Against | Question | Wins | 95% interval | n |\n|---|---|---|---|---|---|---|---|")
    wins = defaultdict(lambda: defaultdict(list))
    for record in load(args.out / "prefer.jsonl").values():
        verdict = parse(record["text"])
        if verdict is None:
            continue
        arm = record.get("arm", "skill")
        letter = "A" if record["first"] == arm else "B"
        for question in ("pursue", "works", "surprising"):
            if verdict.get(question) in ("A", "B"):
                for name in (record["source"], "all"):
                    wins[(record["judge"], name, arm, record["rival"], question)][record["task"]].append(
                        1 if verdict[question] == letter else 0)
    for (judge, source, arm, rival, question), groups in sorted(wins.items()):
        mean, low, high, n = interval(groups)
        result["preference"].append({"judge": judge, "model": source, "arm": arm, "rival": rival, "question": question,
                                     "mean": mean, "low": low, "high": high, "n": n})
        print(f"| {judge} | {source} | {arm} | {rival} | {question} | {mean:.0%} | {low:.0%} to {high:.0%} | {n} |")
    (args.out / "summary.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["generate", "gist", "collide", "prefer", "report"])
    parser.add_argument("--model", default="claude:haiku", help="claude:<alias> or vibe:<alias>")
    parser.add_argument("--judge", default="claude:sonnet")
    parser.add_argument("--arms", nargs="+", default=[a for a in ARMS if a != "prev"], choices=ARMS)
    parser.add_argument("--against", nargs="+", default=["plain", "vs", "nodraw"])
    parser.add_argument("--arm", default="skill", choices=ARMS, help="arm that prefer compares with --against")
    parser.add_argument("--tasks", default="heldout", help="task set in tasks.json")
    parser.add_argument("--prev", type=Path, help="folder of an earlier version of the skill, for the arm prev")
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--vibe-config", default=str(Path.home() / ".vibe" / "config.toml"))
    parser.add_argument("--out", type=Path, default=HERE / "results")
    args = parser.parse_args()
    {"generate": generate, "gist": gist, "collide": collide, "prefer": prefer, "report": report}[args.step](args)


if __name__ == "__main__":
    main()
