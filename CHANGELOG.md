# Changelog

## 1.1.1

- Fixes a mistake in 1.1.0: Claude Code asked for permission before it loaded the skill, and refused to load it where nobody could answer. The skill now loads without a question again, as in 1.0.0. Claude Code asks once when the draw script starts.
- If the script is refused, the agent gets simple commands to pick random lines itself.

## 1.1.0

- The random draw starts reliably. In 133 of 136 test runs on Windows the agent needed exactly one command. Version 1.0.0 needed two to four, or skipped the draw.
- The skill asked Claude Code to allow the draw script in advance. This was a mistake, see 1.1.1.
- Answers on Claude Sonnet took 22 seconds instead of 27 to 31 and cost about a quarter less.
- The benchmark can compare two versions of the skill and has twelve new tasks.

The steps for finding an idea are unchanged, and so is the quality of the ideas as far as we can measure it. [Numbers](evals/README.md#version-110-against-version-100)

## 1.0.0

First release.
