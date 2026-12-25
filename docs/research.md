# Research behind ToTheEdge

What the papers found, what the skill does with it, and where the evidence is weak.

## Why answers cluster

**Preference training favours the typical answer.** Zhang et al. trace mode collapse to the preference data: human raters prefer text that a base model finds likely, even when correctness is equal. Training on those ratings sharpens the peak of the distribution. ([Verbalized Sampling, 2510.01171](https://arxiv.org/abs/2510.01171), ICML 2026)

**Different models share the same peak.** Jiang et al. collected 26,000 open-ended user queries and found strong repetition within one model and similar answers across models. Asking a second model is therefore a weak escape. ([Artificial Hivemind, 2510.22954](https://arxiv.org/abs/2510.22954), NeurIPS 2025)

**It is getting stronger.** A preliminary analysis of three years of model releases reports a significant drop in output diversity over time. ([2608.19437](https://arxiv.org/abs/2608.19437))

**Two mechanisms are at work.** Deng, Brucks and Toubia separate them. Every session starts from the same place, because one model holds everybody's knowledge at once. Within a session, each idea pulls the next one towards itself. Ordinary, randomly sampled personas fix the first problem and beat curated "creative" personas. Reasoning steps fix the second. Both together gave the most diverse ideas in their study, above the human benchmark. ([2602.20408](https://arxiv.org/abs/2602.20408))

## What each step is based on

| Step in the skill | Evidence |
|---|---|
| Map the predictable answers and close whole families | In IDEAFix, prompts that push a model out of its own idea categories clearly beat the control prompts on novelty, diversity and rarity. SCAMPER, C-K theory and Design Thinking brought limited or no improvement on those measures, so the skill does not use them. ([2606.00875](https://arxiv.org/abs/2606.00875)) |
| Map the "original" answers as well | Our own observation, see [the second middle](#the-second-middle). A related result: telling a model to stand out from other likely responses improves diversity at almost no cost. ([2605.30150](https://arxiv.org/abs/2605.30150)) |
| Draw directions with a script | MetaMuse steers ideas with external stimuli instead of the model's internal randomness, and reports better algorithms from it. ([2510.03851](https://arxiv.org/abs/2510.03851)) |
| Ordinary people in the draw | Ordinary personas beat creative ones. ([2602.20408](https://arxiv.org/abs/2602.20408)) |
| Mechanisms written as relations | Analogies built on shared relations produced more diverse and more novel solutions than a plain request for cross-domain ideas. Annotators found them more novel in 78% of pairs, and less often reasonable (67% against 86%), which is why the skill selects hard afterwards. ([2605.11258](https://arxiv.org/abs/2605.11258)) |
| Spread candidates over separate directions | Planning broad directions first and generating inside each gave the best trade-off between diversity, quality and cost. ([2605.30150](https://arxiv.org/abs/2605.30150)) |
| Estimate how likely each candidate is | The core of Verbalized Sampling: diversity in creative writing rose 1.6 to 2.1 times. ([2510.01171](https://arxiv.org/abs/2510.01171)) |
| Select for want and feasibility | More than 100 NLP researchers took part in a study where LLM ideas were rated more novel than expert ideas and slightly less feasible. Novelty is the easy half. ([2409.04109](https://arxiv.org/abs/2409.04109)) |

## The second middle

The papers treat "be original" as a step away from the mode. In our pilot runs it led to another mode. We asked for something "really special", "genuinely original" or that "people haven't seen before", with no skill installed:

- DeepSeek V4.1 Flash, small-town business, 10 runs: 5 were a studio that records older people or digitises family media.
- DeepSeek V4.1 Flash, browser game, 10 runs: 3 were about a rumour passing through a village, and 2 of those had the same title, "Hearsay".
- Claude Haiku 5.5, small-town business, 6 runs: 4 were a family media digitisation studio.
- Claude Haiku 5.5, 3D prop, 6 runs: 3 were tide instruments, a clock, a compass and a music box.
- Claude Sonnet 5.6, 3D prop, 4 runs: 3 were brass tide clocks or tide machines.
- Claude Sonnet 5.6, browser game, 4 runs: 2 were called "Lighthouse Liar".

That is why the skill asks for two lists and why the script refuses to run without the second one.

## Evidence that points the other way

- **Random seeds may be as good as clever ones, and no better.** In research ideation, targeted cross-domain retrieval beat no retrieval (60% to 40%) and did not beat a random, diverse set of seeds. ([2605.11532](https://arxiv.org/abs/2605.11532)) This supports a random draw and speaks against tuning the lists for each domain.
- **Forced analogies do not help models on average.** The effect became positive only for distant sources and the most capable models. ([2603.19087](https://arxiv.org/abs/2603.19087)) Hence the rule to use one or two lines of a direction and drop the rest.
- **A model's own random string can beat an injected number** for creative tasks. ([String Seed of Thought, 2510.21150](https://arxiv.org/abs/2510.21150)) The skill injects content where that baseline injected a number, so the results are not directly comparable. We have not tested the two against each other.
- **LLM judges are poor judges of novelty.** They rate model-written research questions as highly novel while experts disagree ([2606.12071](https://arxiv.org/abs/2606.12071)), and small prompt changes flip their verdicts ([2508.05470](https://arxiv.org/abs/2508.05470)). For novelty our benchmark therefore counts how often another run already had the same idea. The preference votes in it are weaker evidence.

## What we changed after testing

1. The first version showed mechanisms with a name, such as "Remora: a small thing travels far by cleaning something larger". Claude Haiku then designed a "Remora Scraper". The list now holds the relation alone.
2. Mechanisms without materials led straight back to brass and walnut. The texture list was added for that reason.
3. The draw was described as one step among several, and Haiku skipped it in 9 of 20 runs. Those runs included a letter-to-the-future shop and a tide staff. The draw is now the required first tool call, and Haiku used it in 18 of 20 runs.
4. The script accepted a single list of closed families, and models listed only plain ones. It now requires both.
5. The lists of people and textures held finished scenes, 78 and 59 of them. The benchmark exposed it: Claude Sonnet drew "a surveyor who finds that the fence has been wrong for sixty years" and answered with that fence in three of three diorama runs. Other answers copied tractor tyres on a silage sheet or a host whose guests all cancelled. With many users those lists would have become a third middle. People are now joined from 119 roles and 64 situations, textures from 80 surfaces and 44 conditions, and no half tells a story. We measured the skill again after this change, and only the new answers are in the results.
6. Claude Haiku loaded the skill in 19 of 24 runs on three benchmark prompts, because the description did not say that it also applies to one short answer in chat. With the current description it was 24 of 24. We tuned the description on those three tasks, so they say nothing about how reliably the skill loads. The trigger test in `evals/triggers.json` uses other prompts.
7. On Windows `python` is often an empty placeholder, and agents refuse or ask about commands that start with `cd` or chain several attempts. In 136 runs version 1.0.0 never got by with a single command for the draw. Version 1.1.0 gives the full path and the right starter for each system. 133 of 136 runs then needed one command.
8. Version 1.1.0 also had an `allowed-tools` line, so that Claude Code would run the draw script without asking. With that line Claude Code asks before it loads the skill at all, and in runs without a user it refused in 4 of 4. Our benchmark had missed this because it allowed every skill from the start. Version 1.1.1 drops the line.

## What did not help

We tried a quality bar: before choosing, the agent wrote down the most attractive idea it would have had without the draw and had to beat it. On eight tasks the share of blind votes against the plain answer stayed at 59%, and the vote against the version without the draw went from 40% to 37%. The step made the skill longer for nothing, so it is not in there.

For version 1.1.0 we tried a rule taken from research on scientific papers. The papers with the highest impact mostly combine very conventional knowledge and add one unusual combination ([Uzzi et al., Science 2013](https://www.kellogg.northwestern.edu/faculty/research/detail/2013/atypical-combinations-and-scientific-impact)). The agent had to keep one strange part, turn it up and make everything around it as familiar as possible. A first wording made ideas easier to carry out and less surprising. The second one made them more surprising on 12 new tasks (60% of blind votes against version 1.0.0), but the judge did not prefer to pursue them (44%) and did not find them more likely to work (46%). The rule is not in the skill.
