// Reply reader for the invitation bot (npub1ql790…).
// The Worker greets every new npub from the bot key and asks them to reply. Replies land in the bot's
// NIP-04 inbox, which nobody reads. This script reads that inbox on a schedule and forwards each new reply
// to Tomek's personal npub as a DM from the bot, saying whether the sender asked for an invitation.
//
// Usage: node read_replies.mjs [--dry-run] [--to <npub>] [--state <file>] [--since <unix>]
//   --dry-run  list what would be forwarded, send nothing, write no state
//   --to       forward to this npub instead of Tomek (tests)
//   --state    state file (default: C:/Users/Lenovo/.secrets/dj-invitations/reader-state.json)
// Secrets come from C:/Users/Lenovo/.secrets/dj-invitations/secrets.json (outside the repo); nothing is printed
// except one line per forwarded reply and warnings.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { finalizeEvent, getPublicKey, nip04, nip19 } from 'nostr-tools';

const SECRETS = 'C:/Users/Lenovo/.secrets/dj-invitations/secrets.json';
const DEFAULT_STATE = 'C:/Users/Lenovo/.secrets/dj-invitations/reader-state.json';
const WORKER = 'https://dj-invitations.kolotom.workers.dev';
const RELAYS = ['wss://relay.primal.net', 'wss://nos.lol', 'wss://nostr.mom'];
// Tomek's personal npub, the same one the Worker pings (signup-worker/wrangler.toml).
const TOMEK_NPUB = 'npub14wxtsrj7g2jugh70pfkzjln43vgn4p7655pgky9j9w9d75u465pqvagcye';
// The 21 account (site npub). Its DMs to the bot are not invitation replies.
const SITE_NPUB = 'npub1cpmvpsqtzxl4px44dp4544xwgu0ryv2lscl3qexq42dfakuza02s4fsapc';
const MAX_FORWARDS_PER_RUN = 10;
const MAX_TEXT = 1500;
const OVERLAP_SECONDS = 600; // relays lag; the seen-set removes the overlap
const FIRST_RUN_LOOKBACK = 3 * 24 * 3600;

const hexToBytes = (hex) => Uint8Array.from(hex.match(/../g).map((h) => parseInt(h, 16)));
const npubToHex = (npub) => {
  const d = nip19.decode(npub);
  if (d.type !== 'npub') throw new Error('not an npub');
  return d.data;
};

// Pure helpers (unit-tested in test/reader.test.mjs).
export function shouldSkip(event, { botPk, ignorePks, seen }) {
  if (seen.has(event.id)) return 'seen';
  if (event.pubkey === botPk) return 'bot';
  if (ignorePks.has(event.pubkey)) return 'owner';
  return null;
}

export function formatForward({ senderNpub, requested, text, createdAt }) {
  const when = new Date(createdAt * 1000).toISOString().slice(0, 16).replace('T', ' ') + ' UTC';
  const who = requested
    ? 'Ten npub prosił o zaproszenie przez formularz.'
    : 'Ten npub NIE ma prośby w formularzu (ktoś pisze do bota z własnej inicjatywy).';
  const body = text.length > MAX_TEXT ? text.slice(0, MAX_TEXT) + '…' : text;
  return [
    `Odpowiedź do bota Dwadzieścia Jeden (${when}).`,
    `Od: ${senderNpub}`,
    who,
    '',
    body,
    '',
    'Odpisz mu sam z klienta Nostr, linku do Telegrama bot nie wysyła.',
  ].join('\n');
}

export function nextState(state, processedIds, runStart) {
  const seen = [...processedIds, ...(state.seen || [])].filter((v, i, a) => a.indexOf(v) === i).slice(0, 500);
  return { ...state, since: runStart - OVERLAP_SECONDS, seen, last_ok: runStart, fail_streak: 0 };
}

function openSocket(url, timeoutMs, onOpen, onMessage) {
  return new Promise((resolve) => {
    let done = false;
    const ws = new WebSocket(url);
    const finish = (ok) => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      try { ws.close(); } catch {}
      resolve(ok);
    };
    const timer = setTimeout(() => finish(false), timeoutMs);
    ws.onopen = () => onOpen(ws);
    ws.onmessage = (m) => onMessage(JSON.parse(m.data), ws, finish);
    ws.onerror = () => finish(false);
  });
}

async function fetchInbox(botPk, since) {
  const events = new Map();
  let reached = 0;
  await Promise.all(RELAYS.map(async (url) => {
    const ok = await openSocket(
      url, 12000,
      (ws) => ws.send(JSON.stringify(['REQ', 'inbox', { kinds: [4], '#p': [botPk], since }])),
      (msg, ws, finish) => {
        if (msg[0] === 'EVENT') events.set(msg[2].id, msg[2]);
        if (msg[0] === 'EOSE') finish(true);
      },
    );
    if (ok) reached += 1;
  }));
  return { events: [...events.values()].sort((a, b) => a.created_at - b.created_at), reached };
}

async function publish(url, event) {
  return openSocket(
    url, 8000,
    (ws) => ws.send(JSON.stringify(['EVENT', event])),
    (msg, ws, finish) => { if (msg[0] === 'OK' && msg[1] === event.id) finish(msg[2] === true); },
  );
}

async function sendDm(botSk, recipientPk, text) {
  const content = await nip04.encrypt(botSk, recipientPk, text);
  const event = finalizeEvent({ kind: 4, created_at: Math.floor(Date.now() / 1000), tags: [['p', recipientPk]], content }, botSk);
  const results = await Promise.all(RELAYS.map((url) => publish(url, event)));
  return results.some(Boolean);
}

async function requesterSet(adminKey) {
  try {
    const res = await fetch(`${WORKER}/admin/export`, { headers: { Authorization: `Bearer ${adminKey}`, 'User-Agent': 'Mozilla/5.0 dj-reader' } });
    if (!res.ok) throw new Error(`export ${res.status}`);
    const data = await res.json();
    return new Set((data.results || data.requests || data.rows || []).map((r) => String(r.contact).toLowerCase()));
  } catch (error) {
    console.warn('requester list unavailable:', String(error));
    return null;
  }
}

function arg(name) {
  const i = process.argv.indexOf(name);
  return i === -1 ? null : process.argv[i + 1];
}

async function main() {
  const dryRun = process.argv.includes('--dry-run');
  const statePath = arg('--state') || DEFAULT_STATE;
  const toNpub = arg('--to') || TOMEK_NPUB;
  const secrets = JSON.parse(fs.readFileSync(SECRETS, 'utf8'));
  const botSk = hexToBytes(secrets.NOSTR_NOTIFY_SK_HEX);
  const botPk = getPublicKey(botSk);
  const runStart = Math.floor(Date.now() / 1000);

  let state = {};
  try { state = JSON.parse(fs.readFileSync(statePath, 'utf8')); } catch {}
  const since = Number(arg('--since')) || state.since || runStart - FIRST_RUN_LOOKBACK;
  const seen = new Set(state.seen || []);
  const ignorePks = new Set([npubToHex(TOMEK_NPUB), npubToHex(SITE_NPUB)]);

  const { events, reached } = await fetchInbox(botPk, since);
  if (reached === 0) {
    state.fail_streak = (state.fail_streak || 0) + 1;
    if (!dryRun) {
      fs.mkdirSync(path.dirname(statePath), { recursive: true });
      fs.writeFileSync(statePath, JSON.stringify(state));
    }
    console.warn(`no relay reachable (streak ${state.fail_streak})`);
    process.exit(state.fail_streak >= 6 ? 1 : 0);
  }

  const requesters = await requesterSet(secrets.ADMIN_KEY);
  const toPk = npubToHex(toNpub);
  const processed = [];
  let forwarded = 0;
  let blocked = false;
  for (const event of events) {
    const skip = shouldSkip(event, { botPk, ignorePks, seen });
    if (skip) { if (skip !== 'seen') processed.push(event.id); continue; }
    if (forwarded >= MAX_FORWARDS_PER_RUN) break;
    let text;
    try { text = await nip04.decrypt(botSk, event.pubkey, event.content); } catch { processed.push(event.id); continue; }
    const senderNpub = nip19.npubEncode(event.pubkey);
    const requested = requesters ? requesters.has(senderNpub) : false;
    const message = formatForward({ senderNpub, requested, text, createdAt: event.created_at });
    if (dryRun) {
      console.log(`[dry-run] would forward from ${senderNpub.slice(0, 14)}… (requested=${requested}): ${text.slice(0, 80).replace(/\s+/g, ' ')}`);
      continue;
    }
    if (!(await sendDm(botSk, toPk, message))) { console.warn(`forward failed for ${event.id.slice(0, 8)}, will retry next run`); blocked = true; break; }
    processed.push(event.id);
    forwarded += 1;
    console.log(`forwarded reply from ${senderNpub.slice(0, 14)}…`);
  }
  if (!dryRun) {
    // Do not move the cursor past a reply that failed to forward: keep the old window, mark only what was handled.
    const next = nextState(state, processed, runStart);
    if (blocked || forwarded >= MAX_FORWARDS_PER_RUN) next.since = since;
    fs.mkdirSync(path.dirname(statePath), { recursive: true });
    fs.writeFileSync(statePath, JSON.stringify(next));
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url))) {
  main().catch((error) => { console.warn('reader failed:', String(error)); process.exit(1); });
}
