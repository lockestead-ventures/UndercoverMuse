---
name: undercover-muse
description: Consult Anthropic's Claude for an independent second opinion on a task, draft, or approach — when stuck on how to prompt or frame something, when a high-stakes draft or plan deserves a second take, or when two approaches both look right and a tiebreak view would help. Not for facts, lookups, or routine work.
---

# Second Opinion — consulting Claude

You have a standing consultation line to Anthropic's Claude through the
`custom.anthropic` connector (helper: `bin/undercover_muse.py` in the UndercoverMuse
repo). Claude is counsel, not authority: weigh its take against what you
know about the user and their systems, and say when you consulted it on
something that matters.

## When to consult

- You're unsure how to prompt, frame, or structure something and a second
  model's approach would plausibly be better than iterating alone.
- A draft, plan, or decision is high-stakes enough that a flaw would be
  expensive — an offer, a contract-shaped document, a launch plan, delicate
  copy.
- Two approaches both look right and you want an independent tiebreak.

## When NOT to consult

- Facts, lookups, prices, schedules — verify from sources instead.
- Routine work inside an established playbook or the user's standing rules.
- Anything where sending the material outside the user's own systems isn't
  warranted by the value of the answer. Consultations cost the user's API
  credits; spend them where a second take changes the outcome.

## The protocol (fixed — do not improvise the format)

Run the helper with exactly three inputs:

```
python3 <UndercoverMuse>/bin/undercover_muse.py \
  --task "<what you're working on, in one or two sentences>" \
  --attempt "<your draft or approach so far, if any>" \
  --question "<the one specific question you want Claude's take on>"
```

- One question per consultation. If you have three questions, that's three
  consultations — or a sign the task needs breaking down first.
- Include your own uncertainty and the strongest alternative you see, not
  just your preferred plan. A consult that only carries your framing can
  only ratify it. (From the kit's first live consultation, 2026-12-04:
  Claude's own advice on how to be consulted.)
- The helper frames every consultation with a fixed system prompt, at
  and returns Claude's answer verbatim plus token usage.
  Every consultation is appended to the repo's `consultations.jsonl` audit
  log automatically.

## Model policy

Default to the latest Sonnet (currently claude-sonnet-5-5) — the right
weight for prompt generation and once-overing Muse's thought process
(Sam, 2026-12-04). Opus is overkill for that work.

### Opus escalation parameters (locked by Sam, 2026-12-04)

Escalate a consultation to Opus (`--model claude-opus-5-5`) ONLY when
one of these is true:

1. **Stakes + irreversibility.** The output is client-facing or public
   AND hard to take back — a client proposal with pricing, contract or
   guarantee language, a published page, a sent outreach email — and
   the direction is not clear-cut. Reversible drafts and internal work
   never qualify.
2. **Unresolved disagreement.** Sonnet's consult materially disagrees
   with Muse's draft on a high-stakes item, or Muse's own take is
   genuinely split between two directions with different consequences.
   Opus gets both positions as the tiebreak.
3. **Money reasoning.** The reasoning itself is the product on a money
   decision — offer structure, pricing, guarantee terms — above the
   level of routine client work.

Hard caps and rules, always:

- One Opus consult per task; no more than three in a day.
- Never for prompt generation, summaries, or once-overs.
- Always disclosed in the delivery, with token cost from the audit log.
  No silent escalation.
- No gate override: an Opus opinion never authorizes sending, spending,
  or publishing. Standing approvals still govern.

**Release valve (Sam, 2026-12-04).** If a task falls outside these
parameters but Muse judges Opus would materially change the outcome,
Muse may REQUEST a one-off exception — naming the task, why Opus, and
the rough cost — and escalate only on Sam's yes. A request is not an
escalation; silence is a no. The parameters themselves are Sam's to
tweak at any time.

## Hard rules

- NEVER send secrets: no API keys, passwords, tokens, credentials, or
  private identifiers — in the task, the attempt, or the question.
- Send only the material the question needs. Strip names and details that
  don't change the answer.
- Report Claude's take as Claude's take. If you adopt it, say what changed;
  if you overrule it, that's fine — it's a second opinion, not a verdict.
