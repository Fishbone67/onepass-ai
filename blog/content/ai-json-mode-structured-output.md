---
title: AI Structured Output and JSON Mode: Getting Reliable Data Out of Chat Models
description: Chat models return prose; your spreadsheet wants data. What JSON mode and structured output actually do, why 'just ask for JSON' fails, the failure modes that remain, and a no-code workflow for extracting clean data with AI.
faq:
  - q: What is JSON mode in an AI model?
    a: JSON mode is a provider setting that constrains the model to output syntactically valid JSON instead of prose or markdown. Under the hood it works by constrained decoding: tokens that would break JSON grammar are excluded from the model's choices, so every response parses. It guarantees valid JSON structure — it does not guarantee the values inside are correct.
  - q: Does JSON mode guarantee the data is accurate?
    a: No. JSON mode guarantees the container, not the contents. A model in JSON mode will happily produce valid JSON with a hallucinated date, an invented product code or a misread number. Validation of values is a separate step from validation of syntax, and both matter.
  - q: Which AI models support structured output?
    a: Support varies by provider and API surface. OpenAI, Google Gemini and several OpenRouter-hosted models expose JSON mode or schema-guided response formats; some providers offer nothing beyond a well-written prompt. When a model lacks native support, a strict prompt plus a parse-and-retry loop gets most of the way there.
  - q: How do I get clean JSON from a model without JSON mode?
    a: Give the exact JSON shape in the prompt, forbid markdown fences and commentary, keep field names literal, and lower the temperature. Then parse the reply and, if it fails, re-send it to the same model with the parser's error message attached — one retry usually fixes it. This prompt-plus-retry loop catches the vast majority of malformed output.
---

Ask a chat model to "extract the invoice number, date and total" and it will answer beautifully — in a paragraph. Then you ask it to output JSON, and you get JSON wrapped in a sentence, or fenced in markdown, or with a field renamed halfway through. If you have ever tried to paste an AI answer into a spreadsheet, a database or an automation tool, you have met the gap between *prose that looks structured* and *data a machine can use*. JSON mode and structured output exist to close that gap. Here is what they actually do, what they still get wrong, and how to get clean data out of any model — including ones without a JSON mode at all.

## Why "just ask for JSON" fails

The obvious approach — write "respond only in JSON" in your prompt — works often enough to build a habit and fails often enough to break your pipeline. The failure modes are predictable:

- **Conversational wrapper.** "Here is the JSON you requested:" precedes the data. Anything reading the reply now has to strip prose first.
- **Markdown fences.** The reply arrives wrapped in ```json blocks, which are display formatting, not data.
- **Drifting schema.** The model returns `total_cost` in one reply and `totalCost` in the next, or nests the array under an unexpected key. Each reply is valid JSON; none of it matches what your downstream step expects.
- **Truncation.** The model hits its output limit mid-object and the JSON simply ends. Syntactically, it is garbage.
- **Commentary in the tail.** A perfectly good JSON object followed by "Let me know if you'd like any adjustments!" — which no parser survives.

None of these mean the model is bad. Chat models are trained to be helpful conversationalists, and a helpful conversationalist explains itself. Structured output is the setting that tells the model to stop explaining and start emitting data.

## What JSON mode and structured output actually do

The two terms overlap but are worth separating:

- **JSON mode** constrains the model to emit syntactically valid JSON — no prose, no fences, no tail commentary. It guarantees the *container*.
- **Structured output (schema-guided)** goes further: you supply a JSON Schema, and the model is constrained to fill it — exact field names, required keys, enumerated values. It guarantees the *shape*.

Both work through the same mechanism: **constrained decoding**. At each token step, the provider filters the model's probability distribution to exclude any token that would make the output invalid. The model never gets to choose the token that starts a sentence if the schema says an object is due. This is why schema-guided output is so much more reliable than prompting — the constraint is enforced at the sampling level, not the intention level.

Support is broad but not universal. OpenAI's APIs expose `response_format` with JSON mode and strict schema modes; Google's Gemini offers JSON mode and schema-guided response; many models on OpenRouter inherit whatever their provider implements. The practical check: look at the model's API card before designing a pipeline around it. Where native support is missing, the prompt-plus-retry workflow later in this article covers most of the gap.

## Where structured output earns its keep

Any moment an AI answer feeds something other than human eyes, structure stops being optional:

- **Extraction into tables.** Invoices, receipts, contact details, product specs — anything destined for a spreadsheet. The reply becomes rows, not reading material. If you run lists of items through a model, the batch processing workflow pairs naturally with a fixed output shape per row.
- **Classification at scale.** Tagging support tickets, sorting leads, labeling feedback. A schema with an enumerated `category` field prevents the model from inventing a thirteenth category on row forty.
- **Multi-step pipelines.** When one model's output is the next model's input, unstructured prose forces every downstream step to re-parse intent. Structured hand-offs make chains stable.
- **Agents and automations.** An agent decides *what to do* by emitting an action name and parameters. That decision has to arrive as data, or the agent is a very expensive random number generator. The same discipline underlies the no-code agent setup: the persona's output contract is written into its system prompt.

## The failure modes that remain

Structured output removes syntax failures. It does not remove thinking failures, and knowing the difference saves hours of debugging:

- **Valid JSON, wrong facts.** The schema guarantees shape, not truth. A model in strict JSON mode will still hallucinate a plausible-looking `"total": 412.50`. Field-level spot checks stay your job — structure just makes them easy to automate (range checks, enum checks, cross-references).
- **Schema complexity limits.** Deeply nested schemas, very long enumerations or dozens of required fields degrade output quality and can exceed what a provider's constrained decoder handles gracefully. Flat schemas with clear field names outperform clever ones.
- **Truncation still exists.** A 4,000-token output budget ends mid-array regardless of mode. Design outputs to fit: paginate long extractions, or ask for one record per call instead of a whole document per call.
- **Support varies by model.** The same schema can behave differently across providers. If you switch models mid-pipeline — easy in a BYOK workspace — re-test the schema, not just the answers.

## A no-code workflow for clean structured data

You do not need to write a parser to benefit from this. The workflow below runs entirely inside a chat workspace:

1. **Fix the shape first.** Write the exact JSON you want, with one filled example, before touching the prompt. Half of structured-output pain is an underspecified shape.
2. **Put the contract in the prompt.** State: "Reply with only a JSON object matching this shape. No markdown, no explanation before or after. Use exactly these field names." Paste the example. Set temperature low — 0 to 0.3 — since creativity is a defect here.
3. **Validate by round-trip.** Paste the reply back: "Does this JSON match the schema exactly? List any mismatches." The model audits its own structure better than it audits its facts.
4. **Validate the values separately.** Ask a second question — or a second model — to check the extracted values against the source text. Structure and truth are different failure modes; test them differently.
5. **Retry with the error attached.** If a reply is malformed, re-send it with the specific problem: "Your reply contained text before the JSON. Return only the JSON object." One retry fixes the overwhelming majority of violations.

For recurring work, save the prompt as a reusable template so the contract stays versioned alongside the schema — a shape change is one edit, not an archaeology dig.

## What structured output costs

Two cost effects, one direction each. Structured replies cut the conversational padding — no "Certainly! Here is…" — which trims wasted output tokens. But verbose schemas inflate them: long field names, repeated keys across hundreds of records and pretty-printed indentation all bill as output tokens, which typically cost several times more than input tokens. For large extraction runs, compact field names and one-record-per-call designs measurably shrink the bill. Estimate a representative call before committing to a full run, and track actual per-reply costs as the run proceeds.

## The short version

1. JSON mode guarantees valid JSON; structured output guarantees your schema. Prompting alone guarantees neither.
2. The mechanism is constrained decoding — the model physically cannot emit invalid tokens — which is why it beats asking nicely.
3. Structure fixes syntax, not truth: validate values separately from shape.
4. Keep schemas flat, outputs short and temperature low; retry once with the parse error attached when a reply breaks format.
5. Use structure whenever an AI answer feeds a spreadsheet, pipeline or agent — and re-test the schema whenever you switch models.

Get the shape right once, and every reply after it arrives as data you can actually use — which is, in the end, the whole point of asking a machine.
