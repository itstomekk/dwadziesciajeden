# Dwadzieścia Jeden invitation requests

Cloudflare Worker + D1 backend for the invitation form on `/dolacz-do-nas/#invite`.

- Endpoint: `https://dj-invitations.kolotom.workers.dev` (`POST /subscribe`, `GET /health`, `GET /admin/export`)
- Table: D1 `dj-invitations`, unique normalized email/npub, hourly per-IP rate limit
- Protections: strict origin allowlist, consent validation, honeypot, optional blocklist, salted IP hash
- Storage only by default: every request goes to D1 and is read with `GET /admin/export`. Optional NIP-04 DM ping to the 21 and Tomek npubs when the secret `NOSTR_NOTIFY_SK_HEX` is set (off by default). No e-mail is sent.
- Notifications are a deployment precondition: POST returns 503 until all mail, Nostr and admin secrets are configured. No submissions are accepted in the incomplete configuration.

## Local development

```bash
npm install
npm test
npx --yes wrangler@4 dev --local --port 8788 --ip 127.0.0.1
```

Apply `schema.sql` to the local D1 store before testing against Wrangler. The unit tests use a local in-memory D1 stand-in and never call external services.

## Production setup (not yet deployed)

1. Create a dedicated D1 database and make `wrangler.production.toml` with its real id. Keep `wrangler.toml` as the placeholder/local config.
2. Apply `schema.sql` with the production config.
3. Set the secrets `ADMIN_KEY` and `IP_SALT` (required) and optionally `NOSTR_NOTIFY_SK_HEX` with `wrangler secret put`; never store them in this repository.
4. Optional: set `NOSTR_NOTIFY_SK_HEX` to enable Nostr DM pings (`/health` then reports `nostr_notify: true`).
5. Deploy, check `/health` reports `ready: true`, then run CORS and validation probes.
6. Only then switch the site form to this endpoint and deploy the site.

Admin export: `GET /admin/export` or `GET /admin/export?format=csv` with `Authorization: Bearer <ADMIN_KEY>`.

## Reply reader (forwards replies to Tomek)

The Worker greets every new npub from the bot key and asks for a reply. Replies land in the bot's NIP-04 inbox. `reader/read_replies.mjs` reads that inbox from three relays (primal, nos.lol, nostr.mom), decrypts each new DM and forwards it to Tomek's personal npub as a DM from the bot. The forward says who wrote (full npub), whether that npub asked through the form (checked with `/admin/export`), and the text. It never sends a Telegram link: Tomek answers himself from a Nostr client.

- DISABLED 2026-12-22: the same inbox is now read by the weekly Nostr DM scan (`projects/automation/nostr-dm-inbox`, identity `dj_bot`), which also reaches Tomek's digest, so this task would only duplicate it. Re-enable with `Enable-ScheduledTask -TaskName Dwadziescia-Jeden-Odpowiedzi-bota`. Was: every 2 weeks (Monday 10:00, or at the next start if the PC was off) from Windows Task Scheduler (`Dwadziescia-Jeden-Odpowiedzi-bota`, registered by `reader/register_task.ps1`, started through `reader/run_reader.pyw`, no console window). It is not a Hermes cron on purpose: a cron tick writes a session row each time.
- State and log live outside the repo: `C:\Users\Lenovo\.secrets\dj-invitations\reader-state.json` (cursor, last 500 event ids, failure streak) and `reader.log` (only forwards, warnings and errors). Off switch: create `reader.off` in that folder.
- Idempotent: an event id is forwarded once. A failed forward keeps the cursor, so it retries on the next run. If no relay answers, the cursor stays; replies wait on the relays and arrive on the next good run. Exit code 1 only after 6 failed runs in a row (about 3 months at this cadence).
- Skips DMs from the bot itself, Tomek and the 21 account. At most 10 forwards per run.
- Manual run: `node reader/read_replies.mjs --dry-run` lists what it would forward and changes nothing. Tests: `npm test` (`test/reader.test.mjs`).
