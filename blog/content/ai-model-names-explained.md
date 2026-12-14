---
title: AI Model Names Explained: What Version Numbers, Dates and Tiers Actually Mean
description: GPT-4o, Claude 3.5 Sonnet, Gemini 2.0 Flash — model names look like random strings but follow a system. A plain-English decoder for version numbers, tier names, date stamps and preview suffixes.
faq:
  - q: What does "Sonnet" or "Haiku" mean in a Claude model name?
    a: Anthropic uses literary forms as size tiers. Opus is the largest and most capable tier, Sonnet is the balanced mid-tier, and Haiku is the small, fast and cheap tier. The same version number with a different tier name means the same model family at a different size and price point.
  - q: Why do some model names have dates in them, like gpt-4o-2024-08-06?
    a: Date-stamped names are pinned snapshots. Providers continuously update the alias version (plain gpt-4o) with improvements and behavior changes, while the dated name always points to exactly the same weights. Use pinned snapshots when you need reproducible outputs; use the alias when you always want the latest improvements.
  - q: What does "preview", "exp" or "latest" mean in a model name?
    a: Preview and exp mark experimental or pre-release models that may change or disappear without notice. The -latest suffix is a moving alias that always routes to the most recent snapshot of a family. Neither is a stable choice for production work — pin a dated snapshot instead.
  - q: How do I compare models when the names are so inconsistent?
    a: Ignore the names and test behavior. Run the same prompt on several models side by side with cost and speed readouts, and pick by results rather than by decoding marketing labels. A catalog with filters plus a side-by-side comparison makes this a ten-minute exercise.
---

GPT-4o, GPT-4.1, o3, Claude Opus 4, Claude 3.5 Sonnet v2, Gemini 2.0 Flash, Gemini 2.5 Pro. If you have ever stared at a model picker wondering whether "Flash" is worse than "Pro", whether "4.1" is newer than "4o", or why one model has a date glued to the end of its name — you are not alone. Model naming across the major labs is inconsistent by history: each vendor invented its own conventions at a different time, and none of them has ever published a decoder ring. The names do follow a system, though, and once you can read it you can roughly predict what a model costs, how fast it is, and what it is for — before reading a single benchmark. Here is the decoder.

## The anatomy of a model name

Almost every model name is built from the same four blocks, in roughly the same order:

- **Vendor and family:** GPT (OpenAI), Claude (Anthropic), Gemini (Google), Llama (Meta), DeepSeek, Qwen, Mistral. The family tells you the "brand" of weights and usually the training lineage.
- **Generation or version:** the number — 4, 3.5, 2.0. This is the biggest quality jump you can buy: a new generation is a new model trained from scratch or on substantially more data.
- **Tier or variant:** Opus / Sonnet / Haiku, Pro / Flash, mini / nano. This is the size dial within one generation — same family, different amounts of compute behind the answer, and dramatically different prices.
- **Snapshot or status suffix:** a date like 2024-08-06, or a word like preview, latest, instruct, or thinking. This tells you how pinned and how finished the model is.

Read any name this way and the fog lifts fast. "Claude 3.5 Sonnet" parses as family Claude, generation 3.5, mid-size tier. "Gemini 2.0 Flash" is family Gemini, generation 2.0, small-fast tier. "gpt-4o-2024-08-06" is family GPT-4o, pinned to the snapshot from August 6, 2024.

## Version numbers: what the increments actually mean

Version numbers are the most misleading part, because each vendor counts differently.

**OpenAI** has the messiest history. GPT-4, then GPT-4 Turbo, then GPT-4o — where the "o" stands for "omni", meaning natively multimodal, not "one" or an upgrade to eleven. Then GPT-4.1 arrived *after* 4o, which looks like a downgrade if you sort alphabetically and is actually a newer, better generation. Meanwhile the "o" prefix on o1, o3 and o4-mini marks a separate reasoning-model line that is unrelated to GPT-4o's "o" — the same letter, two unrelated meanings, in the same vendor's catalog. The safe rule: never sort OpenAI models by string comparison. Check a release timeline instead, like the one in the <a href="https://fishbone67.github.io/onepass-ai/blog/new-ai-model-releases.html">new model releases tracker</a>.

**Anthropic** counts more conventionally: Claude 3, then 3.5, then 4 — where 3.5 means "a substantial mid-cycle improvement over 3" rather than a full new generation. Within each number, the tier word (Opus, Sonnet, Haiku) carries the size. A "3.5 Sonnet v2" is the second refresh of the 3.5 Sonnet snapshot — same tier, improved weights.

**Google** uses plain decimals: Gemini 1.0, 1.5, 2.0, 2.5. Each half-step is a real generation bump. The tier words — Pro for the flagship, Flash for the fast-and-cheap tier — behave like Anthropic's, and the tiny experimental ones pick up names like Nano.

The practical takeaway: the version number answers "which generation of the family is this," and the answer to "is it newer than X" is always a date, never a sort. When two families are interleaved in a picker, a direct <a href="https://fishbone67.github.io/onepass-ai/blog/gpt-vs-claude-vs-gemini.html">GPT vs Claude vs Gemini comparison</a> settles it faster than trying to infer seniority from the labels.

## Tier names: the size dial hiding in plain sight

Tier names are the most consistent part of the system and the most valuable to read, because tier predicts price and speed better than anything else in the name:

- **Anthropic:** Opus (largest, most expensive, best at hard reasoning), Sonnet (balanced default), Haiku (small, fast, cheapest).
- **Google:** Pro (flagship), Flash (fast and cheap), Flash-Lite and Nano (smallest).
- **OpenAI:** no tier words in the main line, but "mini" and "small" suffixes (o4-mini, GPT-4o mini) mark the budget tier of a family.

The pattern to internalize: tiers within one generation mostly differ by *size*, and size drives latency, price per token, and depth of reasoning in the same direction. A Haiku-class model will not match an Opus-class model on a hard multi-step reasoning task at any temperature, but it will beat it on cost-per-task for classification, extraction, and simple rewriting — often by a factor of 20 or more. Choosing the tier first and the generation second is usually the right order: pick the cheapest tier that survives your actual task, then take the newest generation within that tier. The <a href="https://fishbone67.github.io/onepass-ai/blog/ai-pricing-models-explained.html">AI pricing guide</a> shows how steep the per-token gap between tiers is, and the <a href="https://fishbone67.github.io/onepass-ai/blog/cheapest-ai-model-for-translation.html">translation cost breakdown</a> is a worked example of a task where the smallest tier already wins.

## Date stamps: pinned snapshots and moving aliases

The suffix that confuses people most — a date like gpt-4o-2024-08-06 — exists for reproducibility. Providers update the *alias* (plain gpt-4o) in place: the model you get today is not bit-for-bit the model you got in March. That is usually good (improvements, safety fixes) and occasionally bad (your carefully tuned prompt behaves differently on Monday). The dated name is the antidote: it always routes to the same weights, so your outputs stay reproducible.

Use the two accordingly:

- **Alias (no date):** for chat and everyday work, where "slightly better over time" is what you want.
- **Pinned snapshot (with date):** for anything you will rerun and compare — evaluations, regression tests, content pipelines where a behavior change breaks downstream tooling.

The same logic applies to the "-latest" suffix: it is a moving pointer, not a model. Fine for experimentation; wrong for anything you need to reproduce next month.

## Status suffixes: preview, exp, instruct, thinking

The remaining suffixes are status flags, and they deserve respect:

- **preview / exp:** pre-release or experimental. Capabilities may be impressive, but the model can change or be withdrawn without notice, and rate limits are often tight. Never build anything load-bearing on a preview model.
- **instruct / chat:** legacy markers from the era when base models and instruction-tuned models shipped separately. Modern names omit them; if you see one, it just means "the one that follows instructions," which is what you wanted anyway.
- **thinking / reasoning / R1-style labels:** marks a reasoning-mode variant that spends extra tokens on internal chain-of-thought before answering. Slower and pricier per exchange, stronger on math, code and planning. The <a href="https://fishbone67.github.io/onepass-ai/blog/ai-model-speed-comparison.html">speed comparison guide</a> shows how much latency the reasoning modes add.
- **vision / audio / realtime:** capability markers, usually meaning the model accepts that input modality or streams responses live.

## Why the same model can have three different names

The final confusion is that the same weights can appear under different names in different places: a marketing name ("Claude 3.5 Sonnet"), an API identifier ("claude-3-5-sonnet-20241022"), and a provider-specific alias on aggregator platforms. Aggregators add one more layer — the same model surfaced under multiple providers with different uptime and throughput. None of this changes the underlying model; it changes your route to it. What matters practically is the *pair* of model and provider, because the same model can behave differently (in speed and reliability, not quality) depending on who serves it. The <a href="https://fishbone67.github.io/onepass-ai/blog/ai-api-key-management-platform.html">API key management guide</a> covers how one key on an aggregator maps to many of these names at once.

## How to pick without memorizing any of this

The honest secret is that you do not need to decode names to choose well. The names are marketing; the behavior is measurable:

1. **Filter by what you need,** not by name. Context length, price per million tokens, and modality are attributes you can filter in a catalog — the <a href="https://fishbone67.github.io/onepass-ai/blog/find-the-right-ai-model-fast.html">model filtering workflow</a> narrows 470+ models to a shortlist in minutes without you knowing what "4.1 vs 4o" means.
2. **Test the shortlist on your own prompt.** Run the same question through several candidates side by side with cost and latency readouts — the <a href="https://fishbone67.github.io/onepass-ai/blog/compare-ai-models-side-by-side.html">side-by-side comparison</a> workflow does exactly this, and it beats any naming convention as a decision tool.
3. **Pin what works.** Once a model earns a place in your workflow, note the exact identifier including the date stamp, so a silent alias update never breaks it.

The <a href="https://fishbone67.github.io/onepass-ai/blog/ai-model-benchmarks-explained.html">benchmarks explainer</a> covers why published leaderboards are a weak substitute for this test, and the <a href="https://fishbone67.github.io/onepass-ai/blog/switch-between-ai-models-easily.html">model switching guide</a> shows how to keep several candidates on hand so swapping is a click, not a migration.

## The short version

1. Every name is family + generation + tier + status. Read the blocks, ignore the noise.
2. Never sort versions alphabetically — 4.1 is newer than 4o, and the two "o"s in OpenAI's catalog mean unrelated things.
3. Tier words (Opus/Sonnet/Haiku, Pro/Flash, mini) are the size dial: they predict price and speed more reliably than any other part of the name.
4. Date-stamped snapshots are for reproducibility; aliases and -latest are for always-latest. Preview and exp mean "do not build on this."
5. When names disagree with reality, test behavior: filter a catalog, run a side-by-side on your own prompt, and pin the winner.

Do that, and the model picker stops being a vocabulary exam. You will still see names like "gpt-4o-2024-08-06" — you just will not need to care, because you chose by measurement, not by decoding.

<div class="cta-box">
  <p><strong>470+ AI models. One workspace. $10 once — not per month.</strong></p>
  <p>Free tier works with your own OpenRouter key — model usage is billed by OpenRouter. No subscription.</p>
  <a class="btn" href="https://fishbone67.github.io/onepass-ai/app/index.html">Open OnePass AI — Free</a>
</div>
<h2>More reading</h2>
<ul>
<li><a href="https://fishbone67.github.io/onepass-ai/blog/gpt-vs-claude-vs-gemini.html">GPT vs Claude vs Gemini: An Honest Comparison</a></li>
<li><a href="https://fishbone67.github.io/onepass-ai/blog/new-ai-model-releases.html">New AI Model Releases: How to Track Them Without the Hype</a></li>
<li><a href="https://fishbone67.github.io/onepass-ai/blog/ai-model-benchmarks-explained.html">AI Model Benchmarks Explained</a></li>
<li><a href="https://fishbone67.github.io/onepass-ai/blog/find-the-right-ai-model-fast.html">How to Find the Right AI Model Fast</a></li>
<li><a href="https://fishbone67.github.io/onepass-ai/blog/compare-ai-models-side-by-side.html">Compare AI Models Side by Side on One Prompt</a></li>
</ul>
