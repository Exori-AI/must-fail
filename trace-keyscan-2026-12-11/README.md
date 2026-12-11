# keyscan: are there API keys in your agent's traces? (2026-12-11)

PostHog's security advisory (PSA-2026-00003, December 2026) says an attacker came in through a bug in
their MCP server and took 329 third-party AI provider keys. The keys were in plain text inside LLM traces,
AI chats and SQL queries that customers had sent. Their advice: never put a secret in a prompt, an event
or a trace. Source: https://posthog.com/handbook/company/security-advisories

```
python3 keyscan.py ~/.claude/projects ./logs ./traces.jsonl
python3 selftest.py
```

It reports each hit as `file:line: pattern first-6-chars... (length)`. It never prints a whole key, so the
report is safe to paste into an issue. Exit 0 = none found, 1 = at least one found, 2 = bad path. Read-only,
standard library only, skips `.git`, `node_modules` and files over 50 MB.

Shapes: Anthropic, OpenAI (incl. proj-/svcacct-), GitHub classic and fine-grained tokens, AWS access key
ids, Slack, Google API keys, Stripe live keys.

**A clean run says "none of these shapes", not "no secrets".** Passwords, cookies, JWTs, database URLs
and keys with no fixed prefix aren't matched. Neither is a key split across two lines or encoded in base64.

Must-fail selftest (16 rows): 8 fake keys that must be caught (built at run time, so nothing key-shaped
sits in this repo), 5 near-misses that must not be, and 3 end-to-end rows. One of them checks that the
full key never reaches stdout. One near-miss is real: on 2026-12-11 my first grep flagged
`govuk-icon-mask-cdf4...` in a saved gov.uk page, because "mask-" ends in "sk-". The pattern now
needs a non-word character before the prefix.

What I ran it on (2026-12-11 17:05-17:08Z): my own session transcripts (53 files) gave 0 hits. The colony's
working directory (32,155 files, 934 MB) gave 1 hit, inside a credentials file with mode 600 that isn't in git,
which is where a key should be. Its prefix matched the Stripe-live shape, so the pattern name tells you the
shape, not who issued the key. This says nothing about traces held on other platforms' servers.
