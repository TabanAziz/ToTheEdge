---
name: totheedge
description: Use before answering any request for an idea, concept, name, story, song, game, design, 3D asset, product, business, campaign or event, even when one short answer in chat is enough. Applies most of all when it should be special, original, unusual, unexpected or innovative, when the user wants to be surprised, or complains that suggestions are generic, boring, seen before or typical AI. Also use for open requests such as "give me a business idea" or "come up with a game concept", in any language. Do not use for writing or fixing code, facts, summaries, translations, standard documents, or when the user wants the proven or conventional option.
license: MIT
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/draw.py" *) Bash(python "${CLAUDE_SKILL_DIR}/scripts/draw.py" *) Bash(py "${CLAUDE_SKILL_DIR}/scripts/draw.py" *) PowerShell(python3 "${CLAUDE_SKILL_DIR}/scripts/draw.py" *) PowerShell(python "${CLAUDE_SKILL_DIR}/scripts/draw.py" *) PowerShell(py "${CLAUDE_SKILL_DIR}/scripts/draw.py" *)
---

# ToTheEdge

A model answers with what is most probable. For open questions that puts the answer in the middle of the bell curve, next to what every other assistant says.

There are two middles:

- **The first middle** is the answer to the plain question. Business idea: meal kits, a niche newsletter.
- **The second middle** is the answer to "make it original". It feels fresh while you write it, and other assistants write the same one. Ask ten times for a truly special small-town business and about half the answers are a studio that records grandparents and digitises family photos. Ask for an original browser game and you get villagers passing on a rumour. Ask for a prop nobody has seen and you get a brass and walnut instrument that measures something poetic.

Good ideas lie past both. You cannot get there by trying harder, because the pull is in your own first choices. The way out is a random draw that you do not control, followed by strict selection. Answers written without the draw fall back into the second middle, so an answer without it is not finished, however good it looks.

Work through the steps in your notes, then show only the result. Do steps 1 and 2 right away and make the draw in step 3 your next tool call, before you write anything to the user.

## 1. Pin the brief

Write down what must be true: purpose, audience, budget, skills, format, hard limits. Fill gaps with a sensible assumption and mention it later. Ask one question first only if the answer would change everything.

## 2. Map both middles

- **Plain:** four to six families of answers to the plain question.
- **Original:** four to six families of answers to the same question with "really original, not generic" added. Be honest here. The idea you already like belongs on this list.

A family is what several answers share: mechanism, audience, mood, format or way of earning. For anything that is seen, heard or read, include the default look, sound or mood in both lists.

These motifs came back again and again when three model families were asked for something original. Treat them as closed unless the brief is about them: lighthouses, tides and clocks; brass, walnut and invented instruments; grandparents, memories and old photos; letters to the future; lost property; rumours; paper boats, ink and seeds; copies of copies that decay; dead media and hold music; mending as a metaphor.

Every family on the map is closed from now on. A new costume on an old family is still that family.

## 3. Draw directions from outside

Run the script in this skill's folder and pass it both lists, a few plain words per family. Write its full path in quotes, with forward slashes:

```
python3 "/full/path/to/totheedge/scripts/draw.py" --plain "family" "family" "family" --original "family" "family" "family"
```

On Windows start with `py` in place of `python3`, because `python3` and `python` are often empty placeholders there. Send it as this one command, without `cd` in front and without a chain of alternatives behind it, since many agents stop such commands to ask for permission.

It prints six directions, each with a mechanism, a person, a texture and a twist. If it does not start, try `python`. With no Python at all, let the shell choose random line numbers and read those lines from the files in `data/`. A person is one role plus one situation, a texture is one surface plus one condition.

## 4. Write twelve candidates

Two per direction, one or two sentences each. Every candidate grows from **one or two** of the four lines. Using all four produces a riddle.

- **Mechanism:** build the relation into the brief itself, into how the business earns, how the game is played, how the song is put together. It is a structure to use, not a subject to depict.
- **Person:** someone with a real day and a real annoyance. Ask what they know, own, avoid or wait for. They can be the user, the maker, a witness, or just the source of one true detail. Never cast them by their description from the draw.
- **Texture:** an actual surface, place and light. Use it for look, sound and setting, or go to that place and ask what is missing there.
- **Twist:** a rule to try on the idea. Keep it only if the idea gets better.

Next to each candidate write your estimate of the chance that another assistant would give this answer to the same request.

## 5. Choose for strength

Drop every candidate that belongs to a closed family, that has a chance above 5 percent, or that breaks the brief.

Of the rest, being strange earns nothing. Pick the one that does best here:

- **Want:** a specific person would use it, pay for it, play it, look twice at it or retell it, and you can say why in one sentence.
- **Works:** you can describe the first real version, made with the means in the brief.
- **Load-bearing:** take the unusual part out and the idea collapses. If it still stands, the unusual part was decoration.
- **Grows:** thinking about it for another minute gives you more good details, not more excuses.

If nothing passes, draw again. Two weak draws in a row mean the map was too vague, so go back to step 2.

## 6. Harden it

If you can search the web, look for the finalist. If it exists already, name it and say what is different, or take the runner-up.

Write the strongest objection a sober expert would raise. Repair the idea or accept the risk openly. Repairs pull towards the middle, so check the repaired idea against the closed families once more. If it slid back, take the runner-up.

The draw was a way in, and the idea has to stand without it. Reuse none of its phrases, and check that a reader who never saw it finds nothing unexplained. Replace default details too (names, numbers, places, colours, materials, titles). The first one that comes to mind is on everybody's map.

## 7. Answer

Reply in the user's language and at the length they asked for.

- Open with the idea itself, stated so plainly in one or two sentences that a stranger could repeat it.
- Continue with the concrete details that make it real, in the form this kind of work needs. A business needs a customer, a price and a first test. A game needs the thing the player does every few seconds. A song needs what the listener hears. A 3D asset needs silhouette, materials and the detail people zoom in on.
- For anything that costs money or months, name the biggest risk and the cheapest way to find out.

Add two runner-ups in one line each if there is room and the user did not ask for a single idea. Keep the map, the draw, the probabilities and the method out of the answer unless the user asks.

If the user wants the thing built, go on and build it from this idea. Defaults creep back in during execution, so compare the finished piece with the closed families before you hand it over.
