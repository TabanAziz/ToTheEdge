<p align="center">
  <img src="docs/icon.svg" width="160" alt="ToTheEdge! logo: an exclamation mark with eyes leans over the edge of a cliff">
</p>

<h1 align="center">ToTheEdge!</h1>

<p align="center">
  A skill for coding agents that gets you past the predictable answer.<br>
  Works in Claude Code, Codex and every other agent that supports <a href="https://agentskills.io">Agent Skills</a>.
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

[More examples](docs/examples.md): every answer to all 16 test tasks.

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

**Any other agent that supports skills**, such as Cursor, Gemini CLI or Copilot

```
npx skills add TabanAziz/ToTheEdge
```

You can also copy the folder `skills/totheedge` into your agent's skill folder by hand.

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

The steps come from published work on mode collapse and idea generation, among it [Verbalized Sampling](https://arxiv.org/abs/2510.01171) and [Artificial Hivemind](https://arxiv.org/abs/2510.22954). The evidence for each step is in [docs/research.md](docs/research.md).

## Does it work?

We gave 16 creative tasks to Claude Sonnet, Claude Haiku and DeepSeek, with version 1.0.0 of the skill, without it and in two comparison versions. That makes 576 answers. A judge model compared the ideas without knowing where they came from.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/collision-dark.svg">
  <img src="docs/collision-light.svg" alt="Bar chart: share of ideas that match a plain-prompt answer. Plain prompt 20%, Verbalized Sampling 28%, skill without the draw 6%, ToTheEdge 4%.">
</picture>

- With the skill, 4% of the ideas matched a plain answer. Without it, 20% did.
- In 80% of the comparisons with a plain answer, the judge found the skill's idea less likely to have been heard before.
- Bolder ideas are harder to pull off: the judge rated them more likely to work in 41% of the comparisons.
- On twelve new tasks with version 1.1.0 and the two Claude models, 7% of the ideas matched a plain answer. Without the skill, 40% did.
- The skill loaded in all 60 creative requests and in none of the 58 others, such as code, facts or translations.

[Full results and method](evals/README.md) · [What changed in each version](CHANGELOG.md)

## Contributing

The best contribution is a boring answer: [tell us](https://github.com/TabanAziz/ToTheEdge/issues/new/choose) what you asked and what you got. [CONTRIBUTING.md](CONTRIBUTING.md) explains the lists and how to run the benchmark.

## License

[MIT](LICENSE)
