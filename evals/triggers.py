"""Check that the skill loads for open creative requests and stays out of everything else.

    python evals/triggers.py --model claude:sonnet --reps 2
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import bench
from vibe_runner import Job


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="claude:sonnet")
    parser.add_argument("--reps", type=int, default=2)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--vibe-config", default=str(Path.home() / ".vibe" / "config.toml"))
    parser.add_argument("--out", type=Path, default=bench.HERE / "results")
    args = parser.parse_args()

    prompts = json.loads((bench.HERE / "triggers.json").read_text(encoding="utf-8"))
    jobs = [Job(f"{args.model}|{kind}|{number}|{rep}", prompt, args.model, [bench.SKILL],
                meta={"source": args.model, "kind": kind, "prompt": prompt})
            for kind, items in prompts.items() for number, prompt in enumerate(items) for rep in range(args.reps)]
    path = args.out / "triggers.jsonl"
    bench.run(jobs, path, args)

    counts = defaultdict(lambda: [0, 0])
    for record in bench.load(path).values():
        loaded = bench.skill_loaded(record)
        counts[(record["source"], record["kind"])][0] += loaded
        counts[(record["source"], record["kind"])][1] += 1
        if loaded != (record["kind"] == "should"):
            print(f"unexpected: {record['source']} loaded={loaded}  {record['prompt']}")
    print("\n| Model | Request | Skill loaded |\n|---|---|---|")
    for (source, kind), (loaded, total) in sorted(counts.items()):
        print(f"| {source} | {kind.replace('_', ' ')} trigger | {loaded} of {total} |")


if __name__ == "__main__":
    main()
