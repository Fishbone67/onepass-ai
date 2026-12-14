---
title: Prompt Caching Explained: Pay Less for the Context You Reuse
description: Re-sending the same 50-page document with every message costs you every time. How provider prompt caching works, which workloads save the most, and how to structure prompts so cached context actually gets reused.
faq:
  - q: What is prompt caching in AI APIs?
    a: Prompt caching is a provider-side feature that stores the tokens of a repeated prompt prefix — a long system prompt, a document, a codebase — so subsequent requests that start with the same prefix are billed at a discounted rate for the cached portion, and often respond faster. You opt in or benefit automatically depending on the provider.
  - q: How much does prompt caching save?
    a: Savings depend on the provider and change over time, but cached input is typically billed at a substantial discount — on the order of half to ninety percent off the normal input rate — while output tokens are billed normally. Check your provider's current pricing page for exact numbers.
  - q: Does prompt caching happen automatically in a BYOK workspace?
    a: If the provider supports caching for your request pattern, the discount applies to your key's usage at the provider level — a BYOK workspace does not add or remove it. What a workspace can do is show you the per-reply token cost so you can see whether caching is actually reducing your spend.
  - q: What kind of usage benefits most from caching?
    a: Workloads that re-send a large, stable prefix: long system prompts, a fixed document analyzed across many questions, codebases used in repeated coding sessions, and batch jobs that share one instruction header. Chat conversations where each message appends new content benefit less, because the prefix keeps changing.
---

Every time you ask a follow-up question about a document you attached three messages ago, most AI systems quietly re-send the entire document to the model. You pay for those input tokens again — full price, every message. For long-context work this is the single biggest hidden cost in an AI bill, and it is also the problem prompt caching was invented to solve. Here is how caching actually works, which workloads save the most, and how to structure your prompts so the discount actually applies.

## The problem: prefixes are expensive and repetitive

A model call is stateless. The API does not remember your earlier messages; your client re-sends the whole conversation — system prompt, attached documents, prior turns — with every new message. That design is what makes switching models mid-conversation possible, and it is also why input tokens dominate long-context bills: by message ten of a document-analysis session, you may have paid for the same 40 pages a dozen times.

The [context window guide](https://fishbone67.github.io/onepass-ai/blog/ai-context-window-explained.html) covers why big inputs are expensive; caching attacks the repetition specifically. The insight is that in most real sessions, the first N thousand tokens are **identical across messages** — the same system prompt, the same document, the same codebase. Re-processing identical text is wasted work, both for the provider's GPUs and for your wallet.

## What prompt caching actually does

Prompt caching lets the provider store the internal computation for a prompt prefix — roughly, the model's "reading" of those tokens — keyed to a hash of the prefix content. When a later request starts with the exact same prefix, the provider reuses that stored computation instead of re-processing it. Two things happen:

1. **The cached input is billed at a discount.** Providers price cached input tokens below normal input rates — commonly a fraction of the standard price, with the exact discount published on each provider's pricing page. Output tokens are billed normally; caching changes the input side.
2. **Responses often get faster.** Skipping re-processing shaves latency off the start of the response, which matters for interactive use.

The mechanics matter less than the eligibility rules, because caching is picky. The prefix must match **exactly** — same tokens, same order, same tool definitions. A single changed character in the system prompt invalidates the cache. And cached entries expire after a period of disuse (providers quote lifetimes in minutes to hours), so caching rewards bursts of activity, not one message per day.

## Which workloads save the most

Rank your usage against these patterns:

- **Fixed long system prompts.** If your system prompt is 2,000 tokens of persona, rules and formatting instructions, every single message re-pays it. Caching turns that recurring tax into a one-time-ish cost. This is the most common win.
- **One document, many questions.** Attach a 50-page PDF and interrogate it for an hour: with caching, the document's tokens are billed at the discount after the first read; without it, you re-pay full price per question. The [PDF chat guide](https://fishbone67.github.io/onepass-ai/blog/chat-with-pdf-own-api-key.html) covers the workflow; caching is what makes it affordable at length.
- **Codebases in coding sessions.** Repeated coding turns against the same repo re-send the same files. Caching plus a sensible context strategy is why the [coding model guide](https://fishbone67.github.io/onepass-ai/blog/best-ai-model-for-coding.html) emphasizes keeping sessions focused.
- **Batch jobs with a shared header.** A batch run where every item shares one long instruction prefix benefits on every item after the first. The [batch processing guide](https://fishbone67.github.io/onepass-ai/blog/batch-ai-processing.html) shows how to structure list runs so the prefix stays stable.
- **Multi-model comparison.** Running the same prompt against several models re-sends the same input to each. Caching applies per provider, so it softens — but does not eliminate — the cost of testing one prompt across models, which the [side-by-side comparison guide](https://fishbone67.github.io/onepass-ai/blog/compare-ai-models-side-by-side.html) recommends doing before committing.

What benefits least: short conversations with no stable prefix, and chats where each message introduces entirely new material. If your prompts are short, caching is a rounding error — your bill is dominated by output tokens, which caching does not touch.

## How to structure prompts so caching actually applies

Caching is exact-match, so prompt hygiene is where the savings live:

1. **Put stable content first.** System prompt and attached documents at the top of the context; the volatile user question last. Providers cache prefixes, so whatever changes must come after everything worth caching.
2. **Stop editing the system prompt mid-session.** Adding "and also, be shorter" to your system prompt on message five invalidates the cache for everything. Put per-message instructions in the user message instead.
3. **Keep tool definitions stable.** If your workflow uses tools or structured outputs, changing the tool list changes the prefix. Freeze it for the session.
4. **Batch your questions.** Cache entries expire. Five questions about a document in one sitting cost one read plus four discounted reads; the same five questions spread across a week may cost five full reads. The [token estimator](https://fishbone67.github.io/onepass-ai/blog/estimate-llm-token-count.html) helps you see how big each re-send really is.
5. **Watch the per-reply cost, not the theory.** Whatever the caching rules say, your bill is the ground truth. Per-reply cost readouts — which a BYOK workspace like [OnePass AI](https://fishbone67.github.io/onepass-ai/app/index.html) shows on every answer — tell you whether long-context sessions are actually getting cheaper or whether your prefix keeps changing.

## What caching does not do

Three honest limits. First, **caching discounts input only** — if your cost problem is long outputs, caching will not help; trimming the requested output length will. Second, **caching is provider-side**: it applies to your key's usage at the provider's discretion and rates, and providers change their pricing, so treat any specific discount as "current as of writing." Third, **caching is not a privacy feature** — cached prefixes are still processed by the provider under the same data terms as uncached requests; it changes the price of processing, not who processes it. The [aggregator privacy guide](https://fishbone67.github.io/onepass-ai/blog/ai-aggregator-privacy.html) covers what is and is not stored in a BYOK setup.

## How this fits into a cheaper AI setup

Prompt caching is one of four levers that compound: **route** routine tasks to cheaper models, **trim** the context you re-send, **cache** what remains stable, and **track** the result. The [usage tracking guide](https://fishbone67.github.io/onepass-ai/blog/ai-usage-cost-tracking.html) shows how to watch per-reply costs over time, and the [pricing models explainer](https://fishbone67.github.io/onepass-ai/blog/ai-pricing-models-explained.html) explains why metered billing is the model where these optimizations actually show up in your bill — under a flat subscription, caching savings are invisible because the price never changes.

The practical takeaway: if you regularly work with long documents, long system prompts or codebases, check whether your provider supports prompt caching and structure your prompts to benefit from it. It requires no new tools, no new subscriptions, and no behavior change beyond putting stable content first — just a smaller number on the same bill.
