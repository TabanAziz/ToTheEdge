# Benchmark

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

## Loading

`triggers.json` holds 12 requests that should load the skill and 12 that should not. Claude ran each one twice, DeepSeek once.

| Model | Should load | Should not load |
|---|---|---|
| Claude Haiku 5.5 | 24 of 24 | 0 of 24 |
| Claude Sonnet 5.6 | 24 of 24 | 0 of 24 |
| DeepSeek V4.1 Flash | 12 of 12 | 0 of 10, two more runs were stopped by the usage limit |

## What to keep in mind

- All judging was done by Claude models, and two of the three tested models are Claude models as well.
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

For Mistral Vibe use `--model "vibe:<alias>"` with an alias from your `~/.vibe/config.toml`. The runs use your own login and quota. Our 576 answers cost about 11 US dollars at list price, before judging.
