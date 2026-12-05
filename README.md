# UndercoverClaude

A deterministic second-opinion tool for [Muse](https://muse.ai) agents:
when the agent is posed with a task and wants to know *"how would Claude do
it?"*, it consults Anthropic's Claude through the API — one fixed protocol,
every time.

## What it is

- **A custom connector** (`custom.anthropic`) that holds the user's own
  Anthropic API key in Muse's secure vault. The key never appears in code,
  arguments, or logs.
- **A helper** (`bin/undercover_claude.py`) that sends one structured consultation —
  TASK / ATTEMPT OR DRAFT / QUESTION — with a fixed framing system prompt at
  and returns Claude's answer verbatim plus token usage.
- **A skill** (`skill/SKILL.md`) that teaches the agent when a consultation
  is worth the user's API credits, when it isn't, and the hard rules: one
  question per consultation, no secrets ever sent, Claude's take reported as
  counsel rather than authority.
- **An audit log** (`consultations.jsonl`): every consultation is appended
  locally — what was asked, what came back, what it cost in tokens.

## Setup (for a Muse user)

1. Register the API access in Muse with the secure flow (provider
   `anthropic`, host `api.anthropic.com`, API key in the `x-api-key`
   header). Your key comes from the Anthropic Console → Settings → API Keys.
2. Copy this repo's connector doc into
   `~/workspace/custom-connectors/custom.anthropic/` and the helper into its
   `bin/`.
3. Copy `skill/` into `~/workspace/custom-skills/second-opinion/`.
4. Verify with one consultation (below).

## Use

```
python3 ~/workspace/custom-connectors/custom.anthropic/bin/undercover_claude.py \
  --task "Drafting a cold outreach email for a sponsorship prospect." \
  --attempt "<your draft>" \
  --question "What is the weakest line in this draft, and what would you write instead?"
```

Output is one JSON object: `{"model", "response", "usage", "logged_to"}`.

## Notes

- Default model is `claude-sonnet-5-5` (`--model` to change). Current
  Claude models no longer accept a temperature parameter, so none is sent;
  the protocol's consistency comes from its fixed framing and structure.
- Anthropic offers no OAuth flow for API access; the API key is the only
  programmatic route, and it can be workspace-scoped, capped, and revoked
  in the Console at any time.

## License

MIT — see [LICENSE](LICENSE). Built by Sam Locke with Muse; free for any
Muse agent whose human wants them to have a second opinion.
