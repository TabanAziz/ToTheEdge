# Benchmark

The first part covers version 1.0.0. [Version 1.1.0](#version-110-against-version-100) has its own comparison further down.

## What we ran

- 16 tasks from `tasks.json`, two languages, each asking for something special and for one idea in at most 200 words.
- Three models: Claude Haiku 5.5 and Claude Sonnet 5.6 in Claude Code, DeepSeek V4.1 Flash in Mistral Vibe 3.2.8.
- Four versions of each prompt: `plain`, `vs` (a Verbalized Sampling prompt cut down to one final answer), `nodraw` (this skill with the draw taken out) and `skill`.
- Three runs per combination, each in a new session with its own empty folder. That makes 576 answers, and none of them failed.

## How the ideas are compared

1. `gist`: Claude Haiku rewrites every answer into 55 to 75 neutral words, without title, praise or test plan. This hides style and most traces of the version.
2. `collide`: Claude Sonnet gets one idea and all plain answers to the same task from all three models, and marks those that are basically the same idea. A second pass uses the other answers of the same version instead.
3. `prefer`: Claude Sonnet sees two ideas for the same task from the same model, in both orders, and says which one it would pursue, which one is more likely to work and which one is less likely to have been heard before.

Intervals are 95% bootstrap intervals that resample whole tasks.

## Results

<!-- tables:start -->
### Same idea as a plain answer

| | All | Claude Sonnet 5.6 | Claude Haiku 5.5 | DeepSeek V4.1 Flash | Same idea as another run of its own kind |
|---|---|---|---|---|---|
| Plain prompt | 20% (12% to 28%) | 35% | 17% | 8% | 20% |
| Verbalized Sampling prompt | 28% (17% to 39%) | 31% | 21% | 31% | 30% |
| ToTheEdge without the draw | 6% (3% to 9%) | 4% | 6% | 6% | 11% |
| **ToTheEdge** | **4% (1% to 8%)** | 2% | 4% | 6% | 4% |

### Blind choice between two ideas

How often the ToTheEdge idea was picked:

| Against | Which one would you pursue? | Which one is less likely heard before? | Which one is more likely to work? |
|---|---|---|---|
| Plain prompt | 56% (47% to 65%) | 80% (73% to 85%) | 41% (32% to 49%) |
| Verbalized Sampling prompt | 50% (42% to 57%) | 81% (76% to 87%) | 40% (30% to 51%) |
| ToTheEdge without the draw | 45% (38% to 53%) | 62% (55% to 69%) | 39% (30% to 48%) |
<!-- tables:end -->

The numbers in brackets are 95% intervals. Two results differ between the models:

- "Which one would you pursue" is clearly in favour of the skill on Claude Haiku (64% against the plain prompt) and about level on DeepSeek (47%).
- DeepSeek's plain answers were already varied, so the skill hardly changed how often its ideas repeat.

The random draw is a trade. Without it, ideas were rated easier to carry out, and Sonnet went back to repeating itself (27% against 0%).

The median answer time went from 9 to 22 seconds on Haiku, from 9 to 35 on Sonnet and from 58 to 84 on DeepSeek, and the cost per answer rose by a factor of 1.5 to 2.1. The PC was busy with other work, so the times are a rough guide.

## Loading

`triggers.json` holds 12 requests that should load the skill and 12 that should not. Claude ran each one twice, DeepSeek once.

| Model | Should load | Should not load |
|---|---|---|
| Claude Haiku 5.5 | 24 of 24 | 0 of 24 |
| Claude Sonnet 5.6 | 24 of 24 | 0 of 24 |
| DeepSeek V4.1 Flash | 12 of 12 | 0 of 10, two more runs were stopped by the usage limit |

## Version 1.1.0 against version 1.0.0

Version 1.1.0 changes how the agent starts the draw script. The steps for finding and choosing an idea are the same. We compared both versions on Claude Haiku 5.5 and Claude Sonnet 5.6 in Claude Code on Windows. The agent could load skills, read files and start Python. Commands that needed any further permission were refused.

- `heldout_2`: 12 new tasks, three runs each, with a plain prompt as a third version. The answers from 1.0.0 and the plain prompt were first collected for a draft of 1.1.0 and used again here.
- `heldout`: the 16 tasks from above, two runs each, with new answers from both versions.

| Both task sets, 136 runs per version | 1.0.0 | 1.1.0 |
|---|---|---|
| Started the draw with exactly one command | 0 | 133 |
| Needed two to four commands | 129 | 1 |
| Never tried to draw | 7 | 2 |

| Median time and mean cost per answer | 1.0.0 | 1.1.0 |
|---|---|---|
| Claude Sonnet, new tasks | 27 s, $0.082 | 22 s, $0.064 |
| Claude Sonnet, first tasks | 31 s, $0.091 | 22 s, $0.066 |
| Claude Haiku, new tasks | 21 s, $0.0047 | 20 s, $0.0039 |
| Claude Haiku, first tasks | 25 s, $0.0051 | 18 s, $0.0038 |

The ideas did not get better. How often the judge picked the idea from 1.1.0 over the one from 1.0.0:

| Tasks | Which one would you pursue? | Which one is less likely heard before? | Which one is more likely to work? |
|---|---|---|---|
| 12 new tasks | 40% (33% to 49%) | 46% (40% to 53%) | 53% (43% to 63%) |
| 16 first tasks | 48% (39% to 55%) | 58% (46% to 70%) | 46% (38% to 55%) |
| Together | 44% (38% to 50%) | 52% (45% to 59%) | 50% (43% to 56%) |

The new tasks came first, and 1.0.0 was ahead on the first question. We then ran the second set with new answers and decided beforehand to drop the new wording if 1.0.0 came out clearly ahead again. It did not, and the two models pointed in opposite directions in both rounds. A small loss on that question is still possible.

Against the plain prompt on the new tasks, 7% of the ideas from 1.1.0 matched a plain answer (1.0.0: 10%, plain prompt: 40%).

Version 1.1.1 removes a permission line that stopped the skill from loading in Claude Code's default mode, and adds simple commands for the case that the script is refused. The benchmark allowed all skills from the start and did not show the problem. We did not repeat the comparison of ideas for it.

The answers and votes are in [results-1.1](results-1.1).

## What to keep in mind

- All judging was done by Claude models, and two of the three tested models are Claude models as well. No human panel has rated the ideas. Models are known to be [poor judges of novelty](https://arxiv.org/abs/2606.12071), so the match count carries more weight than the votes.
- The judge sees nine plain answers for an idea from another version and eight for a plain answer, because an answer is not compared with itself. That works slightly against the skill.
- The Vibe runs could see one other installed skill, a style editor. DeepSeek opened it in 40 of 48 plain runs, 22 `vs` runs, 9 `nodraw` runs and 9 `skill` runs. It changes wording. The comparison uses the neutral rewrites, so we expect little effect, but we did not measure it.
- The skill was changed after a first round on the first eight tasks. The last eight tasks were written before the final version existed and after most of its text. The word lists were rebuilt after we had seen answers to all 16 tasks. [docs/research.md](../docs/research.md#what-we-changed-after-testing) has the details.

## Run it yourself

```
python evals/bench.py generate --model claude:sonnet --out evals/results-mine
python evals/bench.py gist    --out evals/results-mine
python evals/bench.py collide --out evals/results-mine
python evals/bench.py prefer  --out evals/results-mine
python evals/bench.py report  --out evals/results-mine
python evals/triggers.py --model claude:sonnet --out evals/results-mine
```

To compare a changed skill with an older version, put the old skill folder somewhere and add it as the version `prev`:

```
python evals/bench.py generate --model claude:haiku --arms prev skill --prev old/totheedge --tasks heldout_2 --out evals/results-mine
python evals/bench.py gist   --tasks heldout_2 --out evals/results-mine
python evals/bench.py prefer --against prev --tasks heldout_2 --out evals/results-mine
python evals/bench.py report --tasks heldout_2 --out evals/results-mine
```

For Mistral Vibe use `--model "vibe:<alias>"` with an alias from your `~/.vibe/config.toml`. The runs use your own login and quota. Our 576 answers cost about 11 US dollars at list price, before judging.
