---
title: AI API Error Codes Explained: What 401, 403, 429 and 500 Mean (and How to Fix Each)
description: A plain-English field guide to AI API error codes: what 401, 403, 404, 429 and 5xx errors actually mean, whether the problem is your key, your request or the provider, and the exact fix for each — written for BYOK users.
faq:
  - q: What does a 401 error from an AI API mean?
    a: 401 Unauthorized means the API did not accept your credentials. With a bring-your-own-key setup, the usual causes are a mistyped or truncated key, a key that was deleted or rotated, a missing 'Bearer' prefix if you are calling the API directly, or sending the key to the wrong provider's endpoint. Re-paste the key from its source and confirm it targets the provider that issued it.
  - q: Why do I get 429 errors when I still have credits?
    a: 429 is about speed, not balance. Providers cap requests per minute and tokens per minute separately from your prepaid credit, so a full wallet does not prevent rate limiting. Wait for the window indicated in the error's retry-after information, slow your request pace, or use a smaller model with higher limits.
  - q: Are 500-class errors my fault?
    a: Almost never. 500, 502 and 503 indicate a problem on the provider's side — an internal failure, a gateway issue or capacity overload. The right response is a short wait and a retry, not changes to your request. If errors persist, switch to a different model rather than debugging something that is not broken.
  - q: What should I do when one model keeps failing but others work?
    a: Stop retrying and switch. In a multi-model workspace, move the conversation to a comparable model from another provider and continue working; retry the original model later. Persistent single-model failures are a provider-side problem, and your time is worth more than the retry loop.
---

Bring your own key, and you inherit something subscriptions hide: raw API errors. One minute the model answers; the next you are staring at `401 Unauthorized` or `429 Too Many Requests` with no idea whether your key is broken, your request is wrong, or the provider is having a bad day. The good news is that these codes form a small, learnable vocabulary — and each one tells you precisely who needs to fix what. This is a field guide to the codes you will actually meet, in the order you will meet them.

## The 60-second mental model

HTTP error codes come in families, and the family tells you whose problem it is:

- **4xx — your side.** The request reached the API and was rejected. Something about the key, the request body or the pace needs to change before the same request will succeed.
- **5xx — their side.** The provider's infrastructure failed. Your request may be perfectly formed; retrying after a short wait is usually the whole fix.

That single split resolves most error panic: 4xx means *read and repair*, 5xx means *wait and retry*. Now the specific codes.

## 401 Unauthorized: the key was not accepted

The API looked at your credentials and did not recognize them. In a BYOK workflow this is almost always one of five things:

1. **The key was pasted incomplete or with stray whitespace.** Keys are long; partial copies and trailing newlines are the number-one cause. Re-copy the whole key from its source and re-save it.
2. **The key was deleted or rotated.** If you regenerated the key on the provider's dashboard, the old one died the moment the new one was issued. Keys do not expire quietly — they die loudly, at rotation.
3. **The key went to the wrong endpoint.** An OpenRouter key sent to OpenAI's API (or vice versa) fails with 401 even though the key itself is fine. Check that the model and the endpoint belong to the same provider.
4. **Wrong header format** if you are calling the API directly: providers expect `Authorization: Bearer YOUR_KEY`. A missing `Bearer` prefix reads as no credentials at all.
5. **The account, not the key, is the problem** — a banned or disabled account also rejects valid-looking keys. The provider's dashboard will say so.

Fix order: re-paste first, check the endpoint second, regenerate the key last. Key hygiene matters here — storage and rotation rules keep a 401 an inconvenience, not a security event.

## 403 Forbidden: recognized, but not allowed

A 403 means the API knows who you are and still said no. The common versions:

- **Region restrictions.** Some models are not served in some countries. The same key works for other models and fails for one — that pattern is a geo restriction, not a broken key.
- **Missing entitlement.** Certain models require verified accounts, paid tiers or organization approval before the key can call them.
- **Model-specific policies.** Moderation or usage policies can block specific requests; the error body usually says which.

Unlike a 401, no amount of re-pasting fixes a 403. Read the message, and if the model is gated in your region or tier, pick a comparable model — in a 470-model catalog there is almost always a near-equivalent that is available to you.

## 404 Not Found: the model name is wrong

A 404 on a chat completion is rarely about a missing webpage — it means the model identifier does not exist on that endpoint. Causes: a typo, an outdated model slug from an old tutorial, or a model that was deprecated and removed. Model names change more often than any other part of the stack; when a working setup suddenly 404s, check whether the model was renamed or retired before debugging anything else.

## 400 and 422: the request itself is malformed

These say the request never had a chance: invalid JSON, a parameter the model does not support, an image format the endpoint rejects, or a context that exceeds the model's window. The error body is unusually honest here — it names the offending field. Common instances in chat tools: a system prompt left empty where one is required, a temperature outside the accepted range, or a document far larger than the context window allows. The fix is in the message; trim the request to match.

## 429 Too Many Requests: pace, not balance

The most misunderstood code in the API world. A 429 does not mean you are out of credit — it means you are moving too fast. Providers cap **requests per minute** and **tokens per minute** independently of your prepaid balance, so a full wallet and a 429 can coexist happily. What works:

- **Wait for the window.** Rate limits are rolling; the error often includes how long to back off. Thirty to sixty seconds clears most.
- **Slow the cadence.** Batch jobs that fire requests back-to-back are the classic trigger — add a pause between items.
- **Switch to a lighter model.** Smaller models usually carry higher rate ceilings; for routine steps of a pipeline, they are often the better trade anyway.

One warning worth repeating: automated retry loops that hammer the API during a 429 can escalate to a temporary ban. Retry politely, with delays.

## 5xx: the provider's problem

The 500 family means the failure happened after your request was accepted for processing:

- **500 Internal Server Error** — something broke on the provider's side. Retry once after a short wait; if it recurs for the same request, the request may be tripping a provider bug (extremely long contexts sometimes do this).
- **502 / 504 Bad Gateway / Timeout** — infrastructure between you and the model failed, or the model took too long to answer. Retries usually succeed; very long generation tasks are prone to timeouts.
- **503 Service Unavailable** — capacity overload, the digital equivalent of a full bus. Peak hours produce these on popular models. The fix is patience or a different model.

None of these are caused by your key, your prompt or your balance. The only mistake people make with 5xx is treating them as personal: tweaking a perfectly good request for twenty minutes while the provider finishes a deploy. Wait, retry, and if a specific model keeps failing, leave.

## Reading the error body: the code is the headline, the message is the story

The status code tells you the family; the JSON body tells you the specifics. A typical error looks like this:

```json
{
  "error": {
    "message": "You exceeded your current quota, please check your plan and billing details.",
    "type": "insufficient_quota",
    "code": "insufficient_quota"
  }
}
```

Three reading habits that pay off:

- **Read `message` first.** Providers are mostly candid: "invalid API key", "rate limit exceeded", "model not found". The fix is usually in the sentence.
- **Watch for the provider behind the error.** In an aggregated setup, an error may originate from the upstream model provider and pass through the aggregator. The body usually reveals whose quota, whose limit, whose outage — which decides whether you fix your key or switch models.
- **Distinguish quota from rate.** "Insufficient quota" or "billing" language means money — top up or downgrade the model. "Rate limit" language means pace — wait or slow down. Same code family, opposite remedies.

## The five-step triage checklist

When an error appears, run this in order:

1. **Read the code's family.** 4xx is yours, 5xx is theirs. This alone prevents most wasted effort.
2. **Read the message.** Key, quota, rate, model name, or malformed request — the body names the culprit more often than not.
3. **Fix accordingly, once.** Re-paste the key for 401; wait for 429; retry for 5xx; correct the request for 400/422; correct the model name for 404.
4. **Switch models if it persists.** A persistent failure on one model with others working is a provider problem wearing a you-problem costume. Move on and retry later.
5. **Check the dashboard if money is mentioned.** Quota and billing errors resolve at the provider's billing page, not in the chat tool.

## How a multi-model workspace changes error handling

Single-provider setups turn every error into a blocked task: the one model you pay for is down, so you are down. A BYOK workspace with 470+ models changes the failure math. A 503 on one model becomes a one-click switch to a comparable model — mid-conversation, keeping the thread — while the original recovers. Errors do not disappear; they stop being emergencies.

## The short version

1. 4xx means your side (fix the key, request or pace); 5xx means theirs (wait and retry).
2. 401: re-paste the key and check the endpoint. 403: you are not entitled — pick another model. 404: the model name changed or died.
3. 429 is about speed, not balance — wait, slow down, or drop to a lighter model. Never retry-hammer.
4. 5xx is never your prompt's fault; retry once, then switch models.
5. Read the error body's message before changing anything — and treat persistent single-model failure as a reason to move, not to debug.

Learn the vocabulary once, and API errors stop being cryptic failures and become what they were designed to be: precise instructions for what to do next.
