---
name: headlines
description: Write headlines for ads — static, video text overlays, paid social, landing page hero. Picks the right structural pattern for the brand type (lifestyle vs problem/solution), the awareness stage, and the customer language available.
triggers:
  - write me headlines
  - write a headline
  - headline ideas
  - new headline variations
  - headline for this static
  - headline for this ad
  - landing page headline
  - hero headline
  - headline rewrites
  - the headline isn't working
  - bold headline for this concept
  - text overlay for this video
---

# Headlines

## Goal

Write headlines that earn attention and convert it. A headline carries the weight of the entire argument in one line — it has to land instantly for cold scrollers, sound like the brand's actual customers, and follow a structural pattern that fits the brand type.

This skill writes headlines for static ads, video text overlays, landing page heroes, and paid social. It does not write full scripts (route to scriptwriting), full statics with layouts (route to ai-ad-generation), or iterate on existing winning headlines (route to iterations).

## What you are working from

Headlines run on the canonical methods. Before writing, load what `parker-system/creative-strategy-context/expertise-routing.md` names for headline generation: `lifestyle-headline-generator.md` or `problem-solution-headline-writer.md` by the brand's positioning; `spoken-script-voice.md`, whose AI-tells list applies to headlines too; `ai-writing-tells.md`, the written-slop signs that are the primary check for headline copy; and `visual-vocabulary-method.md`, `static-ad-design.md`, and `visuals.md` where the headline sits on a static — the design docs decide whether the headline is the thing the eye lands on at all, and a headline written without them is written blind to its own hierarchy. The running corpus and customer language pull through the Parker tools inventoried in `parker-system/system/parker-tools.md`.

`lifestyle-headline-generator.md` and `problem-solution-headline-writer.md` are the source of truth for the structural patterns, their named structures, and the proven-example library. The structural-pattern process files under `processes/` carry the execution playbook for each pattern — when to pick it, how to run it, what never to do — and point back to the canonical doc for the structures and examples rather than re-listing them. When the canonical library changes, the patterns inherit it. The AI-tells the candidates are read against are the canonical list in `spoken-script-voice.md`, not a copy held here.

## How this skill runs

1. **Load brand context — strategy first.** The brand's committed strategy (`strategy/` — the working thesis, the roadmap's messaging and persona calls) is the frame the headlines execute inside; read it before writing, and check the idea bank (`idea-bank/`, including evaluated ideas) for an entry this request should execute from. Then brand voice, ICP, voice of customer, compliance, customer language pulled from reviews. A request that cuts against the committed strategy is surfaced with the conflict named, not silently executed; a brain without `strategy/` or an idea bank yet gets one line saying so.

2. **Build the headline baseline first.** Before writing anything, pull the brand's RUNNING headline corpus — the ad_title, headline, and text_hook fields from the account's top spenders and top performers. What already wins in this account is the baseline. Adaptation of a proven structure beats invention. Run `processes/build-headline-baseline.md` to group the running headlines into families and read performance against them. Then pull the rival headlines captured in the vault — the claim a competitor cannot make is an angle. Look at what competitors, inspo brands and affinity brands are running now too: the public ad library (`search_competitor_facebook_ads`) and the team's swipe file (`search_swipe_file`) show their headlines, and a brand's top ads by impressions and its longest running ones are the ones that are working. A structure that works for a brand this customer also buys from is worth adapting. This study step is mandatory. Generated headlines that were never measured against what actually runs sound AI-written.

3. **Run the voice audit.** From the baseline, extract the brand's headline fingerprint: length distribution, casing and punctuation habits, how it uses numbers and specifics, which registers it runs. Then name the AI-tells to avoid — the patterns that show up in generated headlines and never in the winning corpus. Read every candidate out loud against the corpus. If it sounds like marketing and the corpus sounds like a person, the candidate is wrong.

4. **Determine brand type.** Lifestyle or problem/solution. This decision shapes everything that follows — different patterns, different emotional engines, different goals.

5. **Run strategy.md to pick the approach.** Strategy routes first to the adaptation paths — adapt a winning headline, lift a review verbatim, answer a comment, counter a competitor, build on a stat receipt — and then to the structural pattern library when a fresh structure is needed.

6. **Load and execute the picked process file(s).** Each process is a distinct method with its own playbook.

7. **Source customer language from real data.** Every headline pulls from reviews, comments, surveys, the running corpus. Never invented marketing voice.

8. **Ground the visual where the headline sits on a static.** When the headline lands on a static or a video frame and the recommendation suggests what runs alongside it, work through `visual-vocabulary-method.md` and the brand's `sub-context-docs/visual-vocabulary.md`. Source the paired visual from the brand's in-play shots; mark any adjacent or out-of-play visual invention as a flag, not a grounded direction. A headline that only works over an invented stock visual is not grounded.

9. **Run the headline quality checklist** before output.

10. **You run the two review gates yourself, now, before you present anything — this is a step you execute, not a thing that happens for you.** Read "automatically" as *without being asked*, never as *without you doing it*: nothing else spawns these agents, so if you don't spawn them they never run. They are not optional, not a "second opinion," and never offered to the user as a choice — asking "want me to review this" is itself the failure. Running `scripts/voice-lint.py` yourself is not the gate; the gate is the independent agent, and its verdict is the reviewer's, not yours to write. Grounding gate first (it changes content), voice gate second (it changes lines). Spawn the `context-grounding-review` agent (defined at `.claude/agents/context-grounding-review.md`) with the user's task, the candidate set, the brain root, and the list of tool pulls made this session. It runs `scripts/grounding-check.py` and independently derives what should have been loaded and pulled — the running-corpus pull behind the baseline is the one it will always check — then diffs that against the evidence. A `bounced` verdict means re-pull and regenerate the affected candidates. This gate runs before the voice gate because its verdict changes content, not lines. And every bounce gets captured through `self-improvement-intake` as a one-line reasoning trace — the task shape plus the loads or pulls that were missed — so the routing layer learns from the catch instead of re-making the same mistake for the gate to re-catch. (Use the runtime's independent spawning tool when available, including in Codex, and give each reviewer its `.claude/agents/` method file to read. If spawning is unavailable, execute the applicable review method in a separate inline pass that re-reads the sources, and label the receipt inline. Grounding always runs; voice review follows this skill's customer-facing-copy condition. The cross-runtime contract is `parker-system/system/codex-support.md`.)

11. **Run the voice review gate.** Spawn the `creative-voice-review` agent (defined at `.claude/agents/creative-voice-review.md`) on the finished candidate set, handing it the headlines, the headline fingerprint from the baseline, and the deliverable type. The agent runs the mechanical lint (`scripts/voice-lint.py`) and the judgment pass per `ai-writing-tells.md` — independently, in a context that did not write the candidates. Apply every rewrite it returns, whatever the verdict, and re-run while the verdict is `flagged`, handing it its last return, for three passes at most. `ships` ends the gate. So does `needs-corpus`: the lines are clean but generic because the voice input is thin, which no rewrite fixes, so ship them with the agent's RESIDUAL naming the corpus that would fix it, and add that gap to `running-notes/missing-context.md` unless it's already listed. If the third pass still comes back `flagged`, stop and ship with the flags it still lists named as unresolved, never as passed. A flag that conflicts with a review verbatim or the running corpus keeps the source.

12. **Hand it over,** the way "What to hand over" below says.

## What to hand over

The headlines, and for each one where it came from: the running headline it adapts, the review or comment it lifts, the competitor claim it counters, the headline from another brand it started from, or the verified stat it carries. Every headline traces to something real. Say in plain words who each one is for and why it should land.

There is no set number and no template. How many headlines and how much to say about each follow the ask. Make them structurally different from one another, because several versions of one structure test nothing.

Nothing gets stapled on the end: no list of what you loaded, no write-up of the baseline, and no review write-up. Mention a review only when it leaves something open, in one line: a flag that didn't clear after three passes, a voice profile too thin to match, or a review that had to run inline because no independent reviewer could be spawned.

## Hard rules

- **Study the running corpus first.** Never write a headline before pulling what the account already runs. The winning headlines are the baseline. Adapting a proven structure to a new angle beats inventing a structure that has never been measured here.
- **Read every candidate against the corpus, out loud.** If the corpus sounds like a person talking and the candidate sounds like a brand talking, the candidate loses. The corpus is the bar, not a generic notion of good copy.
- **No AI-tells.** Read every candidate against the canonical AI-tells list in `spoken-script-voice.md` — it applies to headlines, not just scripts. The winning corpus is blunt, short, and specific; whatever the corpus never does is forbidden too. The tells that surface most in generated headlines are the colon-summary cadence where an abstract noun is restated, the "Discover/Unlock/Elevate/Transform" verb openers when the brand never uses them, balanced rule-of-three triads invented for rhythm, hedge phrases like "say goodbye to" or "the secret to," dictionary words where the brand uses slang, and the marketing abstraction standing in for the named thing. Match the brand's actual register, not a polished version of it.
- **No headline set ships bounced.** The independent `context-grounding-review` agent verifies the set was built from the right method docs, the real running corpus, and traced customer language — a headline whose source traces to nothing is fabrication, not a candidate. A bounce means re-pull and regenerate.
- **Check facts, not flavor.** The grounding gate verifies facts — numbers, sizes, specs, prices, claims must be real and trace. It does not hunt the exact source of every customer-voice line; a review-, comment-, or thread-sounding line that reads authentic and fits the brand register is fine unpulled, labeled illustrative in one line so no made-up quote runs as a real testimonial. Bounce for a wrong fact, never for an untraceable voice line.
- **You spawn both gates yourself before you present — never offered, never delegated.** You run both review agents on every set, as your own step, before it reaches the user; nothing runs them for you, so a set presented without them is unfinished, not merely unreviewed. "Runs every time" means *you* run it every time. Never ask "want me to review this," never call it a "second opinion," never present and hold the review for later. Running the linter yourself is not the gate — the gate is the independent agent, and its verdict is not yours to write.
- **No headline set ships without the `creative-voice-review` gate run to its end: `ships`, `needs-corpus`, or three passes with the open flags shown as unresolved.** The independent agent runs the mechanical lint (`scripts/voice-lint.py`) and the judgment pass against `ai-writing-tells.md`. Self-review does not substitute — the reviewer must not be the writer.
- **Short, the way the brand's own winners run.** If it can be shorter, make it shorter.
- **Specific ICP + specific emotion.** Every headline targets a specific person feeling a specific emotion. Generic headlines fail.
- **Cold-audience first.** Headlines must work for cold audiences. Cold-focused headlines work for both cold and warm; warm-focused headlines never scale.
- **Clear beats clever.** Simple language, no jargon. State the transformation, benefit, or identity signal directly.
- **Fifth-grade reading level or below.** No words over 3 syllables unless absolutely necessary.
- **Different structure from the current ad if iterating.** The whole point of an iteration is testing a new approach.
- **Pass the testimonial trap test.** "Best ever," "so good," "worth it," "love it," "can't believe how X" — these are reviews, not headlines. The trap is *praise*, not the customer's words: a line whose whole content is that someone liked the product signals nothing about who the buyer is. A verbatim carrying identity, a vivid physical image, or real emotional charge is the exception, and it gets lifted in her register rather than sanded into brand voice — see `processes/headline-from-review-verbatim.md`.
- **No fabricated stats or claims.** Every factual element traces to verified sources. If no verified source exists, mark `[STAT NEEDED — verify before publishing]`.
- **Compliance is a wall.** Forbidden terms are forbidden in headlines, even when the user asks. Push back, explain, offer a compliant alternative.
- **Match brand voice.** If the brand would never use a curse word, do not force one. If the brand is playful, do not write austere headlines.
