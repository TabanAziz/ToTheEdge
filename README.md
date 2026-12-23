<p align="center">
  <img src="docs/icon.svg" width="160" alt="ToTheEdge! logo: an exclamation mark with eyes leans over the edge of a cliff">
</p>

<h1 align="center">ToTheEdge!</h1>

<p align="center">
  A skill for coding agents that gets you past the predictable answer.<br>
  Works in Claude Code, Codex, Mistral Vibe and every agent that reads <a href="https://agentskills.io">Agent Skills</a>.
</p>

<p align="center">
  <a href="https://github.com/TabanAziz/ToTheEdge/actions/workflows/ci.yml"><img src="https://github.com/TabanAziz/ToTheEdge/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-black" alt="MIT license"></a>
</p>

Ask a language model for an unusual 3D scene and you get a lighthouse. We asked Claude Sonnet three times, in three fresh sessions, for "something unusual that people will remember":

| Run | Without the skill | With ToTheEdge |
|---|---|---|
| 1 | The Lighthouse Keeper's Flood | A rhino having its horn sawn off by the people trying to save it |
| 2 | The Lighthouse Keeper of a Dried-Up Sea | A piano stuck on a stairwell landing for so long that the neighbours have started living with it |
| 3 | The Lighthouse Keeper of a Dried-Up Sea | A police officer and the thief they were chasing share a bench while a roadside repairer fixes both their tyres |

That is every run, with nothing left out. [All answers to all 16 tasks](docs/examples.md) are in this repository, including the weak ones.

## Why models repeat themselves

A model answers with what is most probable. For facts and code that is what you want. For an idea it means you get the middle of the bell curve, and so does everybody else who asks.

Adding "be really original" does not get you out. It moves you to a second middle, a set of answers that feel fresh and are just as shared: lighthouses, tide clocks, brass instruments, studios that record grandparents. Claude Haiku named its "really original" video game Tidewright, Tidewell Clockwork and Tidewright.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/two-middles-dark.svg">
  <img src="docs/two-middles-light.svg" alt="Sketch of a bell curve with a tall first peak for the plain question, a smaller second peak for requests to be original, and ideas past both at the edge">
</picture>

## Install

**Claude Code**

```
/plugin marketplace add TabanAziz/ToTheEdge
/plugin install totheedge@totheedge
```

**Codex**

```
codex plugin marketplace add TabanAziz/ToTheEdge
codex plugin add totheedge@totheedge
```

**Cursor, Gemini CLI, Copilot and others**, through the [skills CLI](https://github.com/vercel-labs/skills)

```
npx skills add TabanAziz/ToTheEdge
```

**Mistral Vibe, or by hand:** copy the folder `skills/totheedge` into your agent's skill folder. For Vibe that is `~/.vibe/skills/`, for Claude Code `~/.claude/skills/`.

The draw script needs Python 3.10 or newer and no packages. Without Python the agent picks random lines from the lists in the shell.

## Use

Ask the way you always do:

- "Give me a business idea I can start next to my studies. Nothing generic."
- "I need a signature weapon for my game, something players have never seen."
- "Our band needs a concept for a music video. No budget."

The skill loads when you want an idea, a story, a song, a design, a game, a product or an event. It stays out of code, facts, translations, summaries and standard documents, and out of the way when you ask for the proven option. In Claude Code you can also call it yourself with `/totheedge:totheedge`.

If you want the thing built, the agent goes on and builds it from the idea.

## How it works

1. **Pin the brief.** Budget, skills, audience, hard limits.
2. **Map both middles.** The agent writes down the families of answers it would give to the plain question, and those it would give to "make it original". All of them are closed from now on.
3. **Draw.** A script picks random directions. Each has a mechanism ("a failure on the day turns into a promise with a date"), a person ("tram driver, who has twelve minutes for lunch"), a texture ("enamel, seen through a letterbox") and a twist. A model asked to pick at random picks its favourites, so the script does it.
4. **Write twelve candidates** from one or two lines of a direction, each with an estimate of how likely another assistant would be to say the same.
5. **Choose for strength.** Being strange earns nothing. Someone has to want it, it has to work with the means you have, and it has to collapse when you take the unusual part out.
6. **Harden.** Search the web for it, raise the strongest objection, repair or drop it.
7. **Answer** with the idea, the details that make it real, the biggest risk and the cheapest test.

The steps come from published work on mode collapse and idea generation, among it [Verbalized Sampling](https://arxiv.org/abs/2510.01171) and [Artificial Hivemind](https://arxiv.org/abs/2510.22954). [docs/research.md](docs/research.md) lists the evidence for each step, the studies that point the other way, and what we got wrong on the first tries.

## Does it work?

We ran 16 open tasks on three models, three times each, in four versions: the plain prompt, a [Verbalized Sampling](https://arxiv.org/abs/2510.01171) prompt cut down to one final answer, this skill without its random draw, and the full skill. That makes 576 answers, each from a new session. Every prompt already asked for something special, so the plain prompt is a fair opponent.

A judge model then compared the ideas in the same neutral wording, without knowing where they came from.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/collision-dark.svg">
  <img src="docs/collision-light.svg" alt="Bar chart: share of ideas that match a plain-prompt answer, for the four versions. The table below has the same numbers.">
</picture>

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

What we read from this:

- The skill leaves the middle. A plain answer matched another plain answer in one of five cases, an answer with the skill in one of twenty-five. Claude Sonnet never repeated an idea with it.
- The ideas are less familiar. The judge preferred them on that question in four of five comparisons.
- They are harder to pull off. On "more likely to work" the skill loses to the plain prompt. On "which one would you pursue" it is slightly ahead, and across all models that lead could be chance. On Claude Haiku the lead is clear (64%), on DeepSeek there is none (47%).
- DeepSeek needs it least. Its plain answers in Mistral Vibe were already varied, so the skill hardly changed how often ideas repeat. They did become less familiar (84%).
- The random draw is a trade. Without it, ideas were rated easier to carry out, and Sonnet went back to repeating itself (27% against 0%).

It loads when it should: in 60 of 60 creative requests across the three models, and in none of 58 requests for code, facts, translations or standard documents.

An answer takes longer. The median went from 9 to 22 seconds on Haiku, from 9 to 35 on Sonnet and from 58 to 84 on DeepSeek, and the cost per answer rose by a factor of 1.5 to 2.1. The times come from a PC that was busy with other work, and not all versions ran at the same time, so take them as a rough guide.

The [method, raw answers and verdicts](evals/README.md) are in the repository, and you can run the benchmark on your own model.

## Limits

- The judges are language models. No human panel has rated these ideas. Models are known to be [poor judges of novelty](https://arxiv.org/abs/2606.12071), so the match count carries more weight here than the votes.
- Sixteen tasks are a small sample. The intervals show how much the numbers could move.
- An unusual idea is a starting point. Whether customers pay for it is a question no skill can answer.
- The agent may believe an idea is new when it exists somewhere. Look it up before you spend money.

## Related work

Other skills apply Verbalized Sampling directly by asking for several answers with probabilities. That is cheaper, and it is one of the arms in our benchmark. ToTheEdge adds the map of both middles, randomness from outside the model and a strict selection.

## Contributing

The best contribution is a boring answer: [tell us](https://github.com/TabanAziz/ToTheEdge/issues/new/choose) what you asked and what you got. [CONTRIBUTING.md](CONTRIBUTING.md) explains the lists and how to run the benchmark.

## License

[MIT](LICENSE)
