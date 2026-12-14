---
title: AI Pricing Models Explained: Per-Token, Per-Message and Per-Month Compared
description: Per-token APIs, per-message plans and flat subscriptions price AI in three different currencies. How each model accumulates cost, worked examples at light and heavy usage, and how to pick the right one.
faq:
  - q: What is the difference between per-token and per-message AI pricing?
    a: Per-token pricing bills you for the actual text processed — both what you send and what the model generates — so cost scales with length and volume. Per-message pricing charges a fixed amount per exchange regardless of length, which is simpler but can overcharge short messages and undercharge long ones. Flat subscriptions charge the same amount every month no matter how much you use.
  - q: Which AI pricing model is cheapest for light users?
    a: For light and bursty usage, metered per-token billing is almost always cheapest, because you pay only for what you actually send. A user who chats a few times a week might spend one or two dollars a month on tokens versus a $20 subscription. Free tiers on top of metered billing can push that to zero.
  - q: When does a flat subscription actually win?
    a: When your usage is heavy and predictable — daily long-context work, high message volume, or features that only exist inside the subscription (exclusive tools, higher limits, integrations). If your metered bill would exceed the subscription price every month, and you use the exclusive features, the flat plan is rational.
  - q: How does OnePass AI price its service?
    a: OnePass AI separates the two costs. The workspace itself has a free tier and a $10 one-time unlock (no renewal), while model usage is metered per token through your own OpenRouter key at OpenRouter's published rates. You see the token cost of each reply as you go.
---

Ask three AI products "what does it cost?" and you will get three answers that are not really comparable: cents per million tokens, dollars per month, or nothing at all until a paywall appears. These are three different pricing models, and they reward three different kinds of users. Picking the wrong one is the most common way people overpay for AI — not because any single price is high, but because the billing model does not match the workload. Here is how each model actually accumulates cost, with worked numbers, and how to match one to how you really work.

## The three pricing models, in one paragraph each

**Per-token (metered API) pricing** charges you for the text that flows through the model: an input rate for what you send and usually a higher output rate for what the model generates. Rates are quoted per million tokens, and a token is roughly three-quarters of a word in English. Nothing is charged when you don't use it. The bill is a direct function of your usage — which makes it cheap for light users and expensive for heavy ones, with no cliff in between.

**Per-message or per-credit pricing** charges a fixed amount per exchange, per image, or per "credit," regardless of how long the exchange is. It is easier to reason about — "about a cent per message" — but it hides the real cost structure: a short greeting and a 30-page document analysis cost the same, which means light messages subsidize heavy ones. It is common in consumer AI apps and image tools.

**Flat subscription pricing** charges the same amount every month — $20 is the familiar number — for access up to some usage limit. It is the simplest to budget and the most expensive when underused. Its economics only work if your usage is high and steady; the provider is betting that the average subscriber uses less than they pay for, and most do.

## A worked example at light usage

Take a realistic light user: someone who drafts a few emails a week, summarizes the occasional document, and asks coding questions now and then. Say that adds up to about 150 exchanges a month, averaging 800 tokens of input and 400 tokens of output each.

At typical frontier-model API rates — a few dollars per million input tokens and somewhat more for output — that month costs roughly **one to two dollars** of tokens. On a $20 subscription, the same usage costs $20. That is a 10x difference for identical output, and it is the single most important number in this article: **below a few hundred exchanges a month, metered billing almost always wins by an order of magnitude.**

This is why the [cheapest way to access AI models](https://fishbone67.github.io/onepass-ai/blog/cheapest-way-to-access-ai-models.html) at low volume is nearly always a metered key, not a plan. And it is why the free tier matters: in a BYOK workspace like [OnePass AI](https://fishbone67.github.io/onepass-ai/app/index.html), free-tagged models cost literally $0 per token, so a light user's bill can be zero.

## The same example at heavy usage

Now change one variable: the user works with long documents daily. Average input jumps to 15,000 tokens per exchange (a 40-page attachment), and volume doubles to 300 exchanges. Now the month is roughly 4.5 million input tokens and 120,000 output tokens — call it **$15–30 at frontier rates**, depending on the model mix.

At this point the math flips. A $20 subscription with generous limits becomes competitive, and a heavy user on the cheapest adequate model may pay less on a flat plan than on frontier-model tokens. Three levers decide which side you land on:

- **Model choice.** Most routine tasks do not need the frontier model. Routing summaries and drafts to a small model cuts the token bill by 10–50x. The [model routing guide](https://fishbone67.github.io/onepass-ai/blog/find-the-right-ai-model-fast.html) covers how to match tasks to model tiers.
- **Context discipline.** Input tokens are the hidden multiplier. Re-sending the same document in every message pays for it every time. The [context window guide](https://fishbone67.github.io/onepass-ai/blog/ai-context-window-explained.html) explains why big inputs dominate bills.
- **Output length.** Output tokens usually cost more per token than input. Asking for "a two-paragraph answer" instead of "an essay" is a direct discount.

## The hybrid reality: most people are both

Here is the part pricing pages do not show: most real users are light for eleven months and heavy for one. A job search, a product launch, a move abroad — usage spikes 10x for a few weeks, then collapses. Under a flat subscription, the spike months are when the subscription finally pays off; the other eleven months you are subsidizing it. Under metered billing, you pay nothing in the quiet months and a modest amount in the spike.

This is the argument behind pay-per-use for AI, and it is why the [subscription audit guide](https://fishbone67.github.io/onepass-ai/blog/one-ai-app-instead-of-many-subscriptions.html) recommends auditing actual usage before keeping any flat plan. Bursty workloads — students, freelancers, seasonal projects — are the natural audience for metered access, as the [freelancer cost guide](https://fishbone67.github.io/onepass-ai/blog/cheap-ai-tools-for-freelancers.html) works through in detail.

## How to compare two offers honestly

When a pricing page gives you a monthly number and another gives you a per-token rate, convert both to **cost per task**. Pick your three most common tasks — say, "summarize a 20-page PDF," "draft an email," "fix a code error" — estimate tokens for each, and compute what each pricing model charges for a month of your real volume. The [cost calculator guide](https://fishbone67.github.io/onepass-ai/blog/ai-api-cost-calculator.html) walks through the arithmetic, and the [value-for-money framework](https://fishbone67.github.io/onepass-ai/blog/best-ai-value-for-money.html) turns it into a ten-minute audit.

Two traps to avoid. First, **the zero state**: a subscription costs $20 whether you use it or not, so an unused month is not "free" — it is the most expensive kind of usage there is. Second, **the feature tax**: some capabilities genuinely exist only inside subscriptions (exclusive tools, integrations, higher rate ceilings). If you need those, price them in honestly rather than pretending the comparison is only about tokens. The [ChatGPT Plus comparison](https://fishbone67.github.io/onepass-ai/blog/chatgpt-plus-alternative-cheaper.html) lists which Plus features you would actually give up.

## Where OnePass AI sits in this picture

OnePass AI deliberately does not sell tokens. It is a workspace: you bring your own OpenRouter key, and model usage is billed by OpenRouter at published per-token rates — OnePass adds no markup on the free tier. The workspace itself is free to use, with a [$10 one-time unlock](https://fishbone67.github.io/onepass-ai/blog/onepass-ai-pricing.html) for premium models that never renews. That structure means your model bill scales down to zero in quiet months, and the platform fee is a single $10 rather than a recurring bet on your future usage.

For comparison shoppers, the practical test is simple: run your real workload for a week on a metered key, read the per-reply cost readouts, and compare that week's total to any subscription you are considering. The [usage tracking guide](https://fishbone67.github.io/onepass-ai/blog/ai-usage-cost-tracking.html) shows how to read those numbers. Most people discover their true monthly AI cost is a fraction of what they assumed — in either direction.

## Who each model is for

- **Per-token metered access** is for light-to-moderate users, bursty workloads, anyone testing models, and anyone who dislikes paying for idle months. Start here.
- **Per-message or per-credit plans** suit occasional users of one specific capability (images, voice) who value predictability over optimization.
- **Flat subscriptions** suit heavy daily users of a single provider's ecosystem who rely on subscription-exclusive features and whose metered equivalent would cost more anyway.

If you are not sure which you are, that uncertainty is itself the answer: metered billing is the only model that charges you in proportion to what you actually get, and it is the only one you can start for free today.
