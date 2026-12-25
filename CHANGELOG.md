# Changelog

## 1.1.0

- The random draw starts reliably. In 133 of 136 test runs on Windows the agent needed exactly one command. Version 1.0.0 needed two to four, or skipped the draw.
- Claude Code no longer asks for permission to run the draw script. The skill allows this one script and nothing else.
- Answers on Claude Sonnet took 22 seconds instead of 27 to 31 and cost about a quarter less.
- The benchmark can compare two versions of the skill and has twelve new tasks.

The steps for finding an idea are unchanged, and so is the quality of the ideas as far as we can measure it. [Numbers](evals/README.md#version-110-against-version-100)

## 1.0.0

First release.
