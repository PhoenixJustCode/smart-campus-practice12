// Practice #12 common contract: start time + duration + blocked flag + fictional bookings
// -> { available, reasonCode, message }. Validation, availability calculation and display are separate.
import { getBookingViolations, MAX_BOOKING_MINUTES, MINUTES_PER_DAY, type ExistingBooking } from './booking';

export type ReasonCode =
  | 'OK'
  | 'INVALID_INPUT'
  | 'PAST_START'
  | 'INVALID_DURATION'
  | 'ENDS_AFTER_MIDNIGHT'
  | 'ROOM_BLOCKED'
  | 'OVERLAP';

export interface Request {
  startTime: string; // HH:MM
  duration: string; // whole minutes, as typed
  blocked: boolean;
}

export interface Room {
  id: string;
  now: number; // fixed current time, minutes after midnight
  bookings: readonly ExistingBooking[];
}

export interface Result {
  available: boolean;
  reasonCode: ReasonCode;
  message: string;
}

export const ROOM: Room = Object.freeze({
  id: 'A-101',
  now: 540, // 09:00
  bookings: Object.freeze([Object.freeze({ start: 600, end: 660 })]), // 10:00–11:00
});

export function label(minutes: number): string {
  return `${String(Math.floor(minutes / 60)).padStart(2, '0')}:${String(minutes % 60).padStart(2, '0')}`;
}

function toMinutes(text: string): number | null {
  const m = /^(\d{1,2}):(\d{2})$/.exec(text.trim());
  if (!m) return null;
  const h = Number(m[1]);
  const min = Number(m[2]);
  return h > 23 || min > 59 ? null : h * 60 + min;
}

// 1. Validation: is the request well-formed and inside the rules for time and duration? (AC1, AC2, AC6)
export function validateRequest(req: Request, now: number):
  | { ok: true; start: number; end: number }
  | { ok: false; result: Result } {
  const start = toMinutes(req.startTime);
  const d = req.duration.trim();
  const duration = /^-?\d+$/.test(d) ? Number(d) : null;
  const fail = (reasonCode: ReasonCode, message: string) => ({ ok: false as const, result: { available: false, reasonCode, message } });
  if (start === null || duration === null) return fail('INVALID_INPUT', 'Enter the start time as HH:MM and the duration as whole minutes.');
  if (start <= now) return fail('PAST_START', `Start time must be after the current time (${label(now)}).`);
  if (duration <= 0 || duration > MAX_BOOKING_MINUTES) return fail('INVALID_DURATION', `Duration must be between 1 and ${MAX_BOOKING_MINUTES} minutes.`);
  return { ok: true, start, end: start + duration };
}

// 2. Availability calculation: reuses the existing rule engine from the earlier practices. (AC3, AC4, AC5)
export function checkRequest(req: Request, room: Room = ROOM): Result {
  const valid = validateRequest(req, room.now);
  if (!valid.ok) return valid.result;
  const [first] = getBookingViolations({ start: valid.start, end: valid.end, now: room.now, blocked: req.blocked, bookings: room.bookings });
  if (!first) return { available: true, reasonCode: 'OK', message: `Available: the room is free from ${label(valid.start)} to ${label(valid.end)}.` };
  switch (first.rule) {
    case 'invalidInterval':
      return { available: false, reasonCode: 'ENDS_AFTER_MIDNIGHT', message: `The booking must end by ${label(MINUTES_PER_DAY)}.` };
    case 'blocked':
      return { available: false, reasonCode: 'ROOM_BLOCKED', message: 'The room is blocked and cannot be booked.' };
    case 'overlap':
      return { available: false, reasonCode: 'OVERLAP', message: `Overlaps the existing booking ${label(first.booking.start)}–${label(first.booking.end)}.` };
    default:
      // startNotAfterNow and tooLong are already rejected by validation
      return { available: false, reasonCode: 'INVALID_INPUT', message: 'Request rejected by the booking rules.' };
  }
}
