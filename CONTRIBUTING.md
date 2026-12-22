# Contributing

The most useful contribution is a boring answer. If the skill gave you something you have seen before, [open an issue](https://github.com/TabanAziz/ToTheEdge/issues/new/choose) with the prompt, the answer, your agent and your model.

## Changing the lists

The files in `skills/totheedge/data/` hold one entry per line. Keep finished scenes out of them. An earlier list had "a surveyor who finds that the fence has been wrong for sixty years", and three of three diorama answers from one model were that fence.

- `mechanisms.txt`: how something works, as a relation between parts. Leave out names, objects and images. "A small thing travels far by doing a favour to something much larger" is good. "Remora fish" is not, because models then design a remora fish.
- `roles.txt` and `situations.txt`: joined to one person, such as "tram driver, who has twelve minutes for lunch". Each half has to fit any other half. No visionaries, no artists with a calling.
- `surfaces.txt` and `conditions.txt`: joined to one texture, such as "enamel, seen through a letterbox". No brass, no lighthouses.
- `twists.txt`: a rule that can be applied to any kind of idea.

## Changing the skill text

A sentence that sounds better can still make the results worse. Run the benchmark before and after, and put both tables in the pull request.

```
python -m unittest discover -s tests
python evals/bench.py generate --model claude:haiku --out evals/results-mine
python evals/bench.py gist    --out evals/results-mine
python evals/bench.py collide --out evals/results-mine
python evals/bench.py prefer  --out evals/results-mine
python evals/bench.py report  --out evals/results-mine
```

The runs use your own Claude Code or Mistral Vibe login and cost what those runs cost. If you tuned the text while looking at the tasks in `evals/tasks.json`, say so and add new tasks, because the old ones no longer test anything.

The tests, the draw script and the benchmark need Python 3.10 or newer and no packages.
