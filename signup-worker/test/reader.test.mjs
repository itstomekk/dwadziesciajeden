import test from 'node:test';
import assert from 'node:assert/strict';
import { formatForward, nextState, shouldSkip } from '../reader/read_replies.mjs';

test('skips seen events, the bot itself and the owners', () => {
  const ctx = { botPk: 'bot', ignorePks: new Set(['tomek']), seen: new Set(['e1']) };
  assert.equal(shouldSkip({ id: 'e1', pubkey: 'x' }, ctx), 'seen');
  assert.equal(shouldSkip({ id: 'e2', pubkey: 'bot' }, ctx), 'bot');
  assert.equal(shouldSkip({ id: 'e3', pubkey: 'tomek' }, ctx), 'owner');
  assert.equal(shouldSkip({ id: 'e4', pubkey: 'someone' }, ctx), null);
});

test('forward text names the sender, says whether they requested, and never contains a Telegram link', () => {
  const asked = formatForward({ senderNpub: 'npub1abc', requested: true, text: 'Z Twittera', createdAt: 1800000000 });
  assert.match(asked, /Od: npub1abc/);
  assert.match(asked, /prosił o zaproszenie przez formularz/);
  assert.match(asked, /Z Twittera/);
  assert.doesNotMatch(asked, /t\.me/);
  const stranger = formatForward({ senderNpub: 'npub1abc', requested: false, text: 'hej', createdAt: 1800000000 });
  assert.match(stranger, /NIE ma prośby/);
  const long = formatForward({ senderNpub: 'npub1abc', requested: true, text: 'a'.repeat(5000), createdAt: 1800000000 });
  assert.ok(long.length < 1800);
});

test('state keeps at most 500 unique ids, moves the cursor back by the overlap and resets the failure streak', () => {
  const state = { seen: Array.from({ length: 600 }, (_, i) => `old${i}`), fail_streak: 3 };
  const next = nextState(state, ['new1', 'old0'], 10000);
  assert.equal(next.seen.length, 500);
  assert.equal(next.seen[0], 'new1');
  assert.equal(next.seen.filter((id) => id === 'old0').length, 1);
  assert.equal(next.since, 10000 - 600);
  assert.equal(next.fail_streak, 0);
});
