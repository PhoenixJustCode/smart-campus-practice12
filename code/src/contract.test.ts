// The eight shared acceptance tests T1–T8 (same inputs as the low-code version) plus edge cases.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkRequest, ROOM } from './contract';

const run = (startTime: string, duration: string, blocked = false) => checkRequest({ startTime, duration, blocked });
const code = (r: ReturnType<typeof run>) => [r.available, r.reasonCode];

test('T1 AC1-AC5: valid free interval 11:30 for 60 min -> Available', () => {
  assert.deepEqual(run('11:30', '60'), { available: true, reasonCode: 'OK', message: 'Available: the room is free from 11:30 to 12:30.' });
});
test('T2 AC3: 10:30 for 60 min overlaps 10:00-11:00 -> Unavailable', () => {
  assert.deepEqual(run('10:30', '60'), { available: false, reasonCode: 'OVERLAP', message: 'Overlaps the existing booking 10:00–11:00.' });
});
test('T3 AC4: blocked room -> Unavailable', () => {
  assert.deepEqual(code(run('11:30', '60', true)), [false, 'ROOM_BLOCKED']);
});
test('T4 AC2: duration 0 -> validation error', () => {
  assert.deepEqual(run('11:30', '0'), { available: false, reasonCode: 'INVALID_DURATION', message: 'Duration must be between 1 and 120 minutes.' });
});
test('T5 AC2: duration 121 -> validation error', () => {
  assert.deepEqual(code(run('11:30', '121')), [false, 'INVALID_DURATION']);
});
test('T6 AC1: past start 08:00 -> validation error', () => {
  assert.deepEqual(run('08:00', '60'), { available: false, reasonCode: 'PAST_START', message: 'Start time must be after the current time (09:00).' });
});
test('T7 AC3: adjacent 11:00 for 60 min (touches the end) -> Available', () => {
  assert.deepEqual(code(run('11:00', '60')), [true, 'OK']);
});
test('T8 AC5: booking data unchanged after all checks', () => {
  const before = JSON.stringify(ROOM.bookings);
  for (const [s, d, b] of [['11:30', '60', false], ['10:30', '60', false], ['11:30', '60', true], ['11:30', '0', false], ['11:30', '121', false], ['08:00', '60', false], ['11:00', '60', false]] as const) run(s, d, b);
  assert.equal(JSON.stringify(ROOM.bookings), before);
  assert.ok(Object.isFrozen(ROOM.bookings));
});
test('extra AC3: adjacent before, 09:30 for 30 min -> Available', () => {
  assert.deepEqual(code(run('09:30', '30')), [true, 'OK']);
});
test('extra AC2: exactly 120 minutes -> Available', () => {
  assert.deepEqual(code(run('12:00', '120')), [true, 'OK']);
});
test('extra AC1: start exactly now 09:00 -> validation error', () => {
  assert.deepEqual(code(run('09:00', '30')), [false, 'PAST_START']);
});
test('extra AC6: malformed input -> understandable message', () => {
  for (const [s, d] of [['9am', '60'], ['11:30', ''], ['11:30', '1.5'], ['25:00', '60'], ['', '']]) {
    assert.deepEqual(run(s, d), { available: false, reasonCode: 'INVALID_INPUT', message: 'Enter the start time as HH:MM and the duration as whole minutes.' });
  }
});
test('extra: ending after midnight -> Unavailable', () => {
  assert.deepEqual(code(run('23:30', '60')), [false, 'ENDS_AFTER_MIDNIGHT']);
});
test('extra AC2: negative duration -> validation error', () => {
  assert.deepEqual(code(run('11:30', '-30')), [false, 'INVALID_DURATION']);
});
