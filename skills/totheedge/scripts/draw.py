#!/usr/bin/env python3
"""Draw idea directions from real randomness.

A language model that is asked to "pick something random" picks its favourites.
This script picks instead. Each direction combines a mechanism, a person, a
texture and a twist from the lists in ../data, and nothing repeats in one draw.
People and textures are joined from two halves, so that the lists hold no
finished scenes that an agent could copy.

Both lists of closed families are required, because the draw only helps an agent
that has written down where the predictable answers are: the plain ones, and the
ones that every assistant gives when it is asked to be original.

    python draw.py --plain "meal kits" "newsletter" "repair cafe" \\
                   --original "recording grandparents" "letters to the future" "shop for one object"

    -n 4        four directions instead of six
    --seed 7    repeat an earlier draw
"""

import argparse
import random
import secrets
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def load(name):
    lines = (DATA / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip()]


def draw(count, seed):
    rng = random.Random(seed)
    pick = {name: rng.sample(load(name), count)
            for name in ("mechanisms", "roles", "situations", "surfaces", "conditions", "twists")}
    people = [f"{role}, who {situation}" for role, situation in zip(pick["roles"], pick["situations"])]
    textures = [f"{surface}, {condition}" for surface, condition in zip(pick["surfaces"], pick["conditions"])]
    return list(zip(pick["mechanisms"], people, textures, pick["twists"]))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Draw random idea directions.")
    parser.add_argument("--plain", nargs="+", required=True, metavar="FAMILY",
                        help="three or more families of answers to the plain question")
    parser.add_argument("--original", nargs="+", required=True, metavar="FAMILY",
                        help="three or more families of answers to 'make it really original'")
    parser.add_argument("-n", type=int, default=6, help="number of directions (1 to 12, default 6)")
    parser.add_argument("--seed", type=int, help="repeat the draw with this seed")
    args = parser.parse_args(argv)
    if not 1 <= args.n <= 12:
        parser.error("-n must be between 1 and 12")
    for name in ("plain", "original"):
        if len(getattr(args, name)) < 3:
            parser.error(f"--{name} needs at least three families; map both middles first")

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    seed = secrets.randbelow(10**9) if args.seed is None else args.seed
    print(f"seed {seed}\n\nClosed, also in a new costume:")
    for family in args.plain + args.original:
        print(f"  - {family}")
    for number, (mechanism, person, texture, twist) in enumerate(draw(args.n, seed), 1):
        print(f"\n{number}. mechanism  {mechanism}\n   person     {person}"
              f"\n   texture    {texture}\n   twist      {twist}")
    print("\nNext: two candidates per direction, each from one or two of its four lines.")


if __name__ == "__main__":
    main()
