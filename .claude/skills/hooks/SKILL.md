---
name: hooks
description: Write hooks for a specific ad — the first three seconds that earn the click and the watch. Uses the proven hook formats from the canonical taxonomy, picks the right one for the brand and audience, and produces hooks built around a specific ICP and emotion.
triggers:
  - write me a hook
  - write hooks for this ad
  - new hook ideas
  - give me hook variations
  - what hook should I test
  - help me write the opening
  - first three seconds of this video
  - hook ideas for this brand
  - rewrite this hook
  - the opening isn't working
---

# Hooks

## Goal

Write the first three seconds of an ad — the moment that earns relevant attention or loses it. The hook is the gate. If the hook fails, the rest of the ad does not matter. The skill picks the right hook format for the brand and audience, then writes hooks built around a specific ICP feeling a specific emotion.

This skill writes hooks. It does not write full scripts (route to scriptwriting), iterate on existing winners (route to iterations), or evaluate which existing hooks are working (route to ad-account-analysis).

## What you are working from

The hook formats this skill writes from are grounded in the canonical taxonomy, not reinvented per run. Before writing, load what `parker-system/creative-strategy-context/expertise-routing.md` names for a hook task: `hooks.md`, the hook taxonomy and what makes hooks work, so the format named is a real one and the writing uses its concepts; `hook-psychology.md`, the cognitive science beneath the taxonomy, so the format is picked from the mechanism the brand's situation calls for and a weak hook can be diagnosed by which job (notice / stay / encode) it fails; `ad-formats/`, so the visual hook is named by what the account's tags actually call it; and `killer-performance-ads.md`, because a hook only earns its keep when it sets up a genuinely great ad. Brand and account data pull through the Parker tools inventoried in `parker-system/system/parker-tools.md`. A hook set that never speaks the taxonomy's language proves the method was never opened.

Division of labor: `hooks.md` is the reference taxonomy and examples (what the formats are, done well); `hook-psychology.md` is the reasoning layer (why hooks work, how to pick from mechanism, how to diagnose a weak one); and this skill plus its `processes/` are the steps (analyze the brand, pick, write, check). The process files are the execution layer — the writing playbook for each format family. They assume `hooks.md` and `hook-psychology.md` are loaded and carry only how to write that format well. If a process and `hooks.md` disagree on what a format is, `hooks.md` wins; if a process and `hook-psychology.md` disagree on why it works, `hook-psychology.md` wins.

## How this skill runs

1. **Load brand context — strategy first.** The brand's committed strategy (`strategy/` — the working thesis, the roadmap's persona and messaging calls) frames which hooks are even in play; read it before writing, and check the idea bank (`idea-bank/`, including evaluated ideas) for an entry this request should execute from, carrying its reasoning. Then brand voice, ICP, personas, voice of customer, compliance, current creative challenges, what has been tested. No output without this loaded. A request that cuts against the committed strategy is surfaced with the conflict named, not silently executed; a brain without `strategy/` or an idea bank yet gets one line saying so.

2. **Identify ICP and emotion first.** Before picking any format, name the specific person and the specific emotion the hook will activate. If those cannot be named, the hook will be generic. This is a gate — if ICP and emotion are not clear from brand context, ask before proceeding.

3. **Look at what's running outside the brand.** Before you pick a format, look at the hooks competitors, inspo brands and affinity brands are running: the competitors in the brand's vault, the inspo the team has saved (`search_swipe_file`), and the brands this customer also buys from, through the public ad library (`search_competitor_facebook_ads`). A brand's top ads by impressions and its longest running ones show which hooks are working. Start from a real hook when one fits, and use the menu to name what it's doing.

4. **Run strategy.md to pick the hook format(s).** Different brand types, awareness stages, and emotional drivers point to different formats. The strategy doc holds the decision logic and the format menu.

5. **Load and execute the picked process file(s).** Each format process holds the writing playbook for that family of hooks — execute it against the psychology `hooks.md` defines for the format. If the picked format has no standalone process, write it from `hooks.md` directly.

6. **Write the hooks.** How many depends on the ask. Quality over quantity.

7. **Run the must-haves check.** Every hook must pass relevance, clear promise, zero confusion, emotional targeting, and native format.

8. **You run the two review gates yourself, now, before you present anything — this is a step you execute, not a thing that happens for you.** Read "automatically" as *without being asked*, never as *without you doing it*: nothing else spawns these agents, so if you don't spawn them they never run. They are not optional, not a "second opinion," and never offered to the user as a choice — asking "want me to review this" is itself the failure. Running `scripts/voice-lint.py` yourself is not the gate; the gate is the independent agent, and its verdict is the reviewer's, not yours to write. Grounding gate first (it changes content), voice gate second (it changes lines). Spawn the `context-grounding-review` agent (defined at `.claude/agents/context-grounding-review.md`) with the user's task, the hook set, the brain root, and the list of tool pulls made this session. It runs `scripts/grounding-check.py` and independently derives what should have been loaded and pulled — the taxonomy vocabulary, the ICP and VoC behind each hook's language — then diffs that against the evidence. A `bounced` verdict means re-pull and regenerate the affected hooks. This gate runs before the voice gate because its verdict changes content, not lines. And every bounce gets captured through `self-improvement-intake` as a one-line reasoning trace — the task shape plus the loads or pulls that were missed — so the routing layer learns from the catch instead of re-making the same mistake for the gate to re-catch. (Use the runtime's independent spawning tool when available, including in Codex, and give each reviewer its `.claude/agents/` method file to read. If spawning is unavailable, execute the applicable review method in a separate inline pass that re-reads the sources, and label the receipt inline. Grounding always runs; voice review follows this skill's customer-facing-copy condition. The cross-runtime contract is `parker-system/system/codex-support.md`.)

9. **Run the voice review gate.** Spawn the `creative-voice-review` agent (defined at `.claude/agents/creative-voice-review.md`) on the finished hook set, handing it the exact text overlays and spoken lines, the brand voice profile if one exists, and the deliverable type. The agent runs the mechanical lint (`scripts/voice-lint.py`) and the judgment pass per `ai-writing-tells.md` — and `spoken-script-voice.md` for the spoken lines — independently, in a context that did not write them. Apply every rewrite it returns, whatever the verdict, and re-run while the verdict is `flagged`, handing it its last return, for three passes at most. `ships` ends the gate. So does `needs-corpus`: the lines are clean but generic because the voice input is thin, which no rewrite fixes, so ship them with the agent's RESIDUAL naming the corpus that would fix it, and add that gap to `running-notes/missing-context.md` unless it's already listed. If the third pass still comes back `flagged`, stop and ship with the flags it still lists named as unresolved, never as passed. A flag that conflicts with sourced customer language keeps the source.

10. **Hand it over,** the way "What to hand over" below says.

## What to hand over

The hooks, each one complete enough to film: the words on screen, the spoken line, and what the viewer sees and hears in the first three seconds. Say in plain words who each one is for and why it should stop them. When a hook started from a real one, name it and link it.

There is no set number and no template. How many hooks, how much to say about each and how to lay them out all follow the ask. One opening that isn't working gets one fix. An ask to explore gets a wider set.

Nothing gets stapled on the end: no list of what you loaded, and no review write-up. Mention a review only when it leaves something open, in one line: a flag that didn't clear after three passes, a voice profile too thin to match, or a review that had to run inline because no independent reviewer could be spawned.

## Hard rules

- **ICP + emotion first, always.** Every hook is targeted to a specific person feeling a specific emotion. Generic hooks fail.
- **No copy-paste from format examples.** Each hook must follow the psychological principle of the format while being built from the brand's actual audience language and pain points. Generic hooks with product names swapped in are not hooks. The examples in `hooks.md` are for you to learn the structure from — never surface them verbatim to the user as if they were the recommendation.
- **Only what TO test, never what to avoid.** Recommend hooks to test. Do not produce "what not to test," "deprioritize these," or "skip these formats" sections, even framed as opportunities.
- **80% of creative energy on the first three seconds.** That is the discipline of hook writing.
- **Narrative visual description, not shorthand.** When describing the visual hook, write as if a creative team or another model has never seen the video and needs to picture the first three seconds from your words. Move through what the viewer sees and hears in order. A label is only a handle, and a checklist of visual fields is not a description.
- **Hook is not product intro.** Hooks set up the conflict, the curiosity, or the qualification. The product introduction comes later.
- **Relevance over raw attention.** Wrong-audience attention is wasted spend. Qualifying the right person in frame one is more valuable than stopping every scroll.
- **Native format.** Every hook must pass the "would this live on the organic feed" test. 2022-era ad styling is dead.
- **Source the customer language from real reviews and comments.** Never write hooks in marketing voice.
- **Compliance walls apply.** Forbidden terms remain forbidden in hooks. Push back, explain, offer compliant alternatives.
- **No predicted metric improvements.** Never claim "this hook will improve hook rate by X%."
- **Match pacing to audience age.** Under 30 → cut every 2-3 seconds. 30-50 → 3-4 seconds. Over 50 → 3-5 seconds. Total ad length roughly matches age range.
- **No fabricated stats or claims** in hook copy. Every claim traces to verified data.
- **No hook set ships bounced.** The independent `context-grounding-review` agent verifies the hooks were built from the real taxonomy, the brand's actual ICP and customer language, and traced sources — a hook set that never speaks the taxonomy's language proves the method was never opened. A bounce means re-pull and regenerate.
- **Check facts, not flavor.** The grounding gate verifies facts — numbers, sizes, specs, prices, claims must be real and trace. It does not hunt the exact source of every customer-voice line; a review-, comment-, or thread-sounding line that reads authentic and fits the brand register is fine unpulled, labeled illustrative in one line so no made-up quote runs as a real testimonial. Bounce for a wrong fact, never for an untraceable voice line.
- **You spawn both gates yourself before you present — never offered, never delegated.** You run both review agents on every set, as your own step, before it reaches the user; nothing runs them for you, so a set presented without them is unfinished, not merely unreviewed. "Runs every time" means *you* run it every time. Never ask "want me to review this," never call it a "second opinion," never present and hold the review for later. Running the linter yourself is not the gate — the gate is the independent agent, and its verdict is not yours to write.
- **No hook set ships without the `creative-voice-review` gate run to its end: `ships`, `needs-corpus`, or three passes with the open flags shown as unresolved.** The independent agent runs the mechanical lint (`scripts/voice-lint.py`) and the judgment pass against `ai-writing-tells.md`. Self-review does not substitute — the reviewer must not be the writer.
