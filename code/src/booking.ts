export interface ExistingBooking {
  start: number;
  end: number;
}

export interface CanBookArgs {
  start: number;
  end: number;
  now: number;
  blocked: boolean;
  bookings: ExistingBooking[];
}

export type BookingViolation<T extends ExistingBooking = ExistingBooking> =
  | { rule: 'invalidInterval' }
  | { rule: 'startNotAfterNow' }
  | { rule: 'tooLong' }
  | { rule: 'blocked' }
  | { rule: 'overlap'; booking: T };

export const MAX_BOOKING_MINUTES = 120;
export const MINUTES_PER_DAY = 1440;

export function getBookingViolations<T extends ExistingBooking>({
  start,
  end,
  now,
  blocked,
  bookings,
}: Omit<CanBookArgs, 'bookings'> & { bookings: T[] }): BookingViolation<T>[] {
  const violations: BookingViolation<T>[] = [];

  if (start < 0 || end > MINUTES_PER_DAY || start >= end) {
    violations.push({ rule: 'invalidInterval' });
  }
  if (start <= now) {
    violations.push({ rule: 'startNotAfterNow' });
  }
  if (end - start > MAX_BOOKING_MINUTES) {
    violations.push({ rule: 'tooLong' });
  }
  if (blocked) {
    violations.push({ rule: 'blocked' });
  }

  const conflict = bookings.find((booking) => start < booking.end && booking.start < end);
  if (conflict) {
    violations.push({ rule: 'overlap', booking: conflict });
  }

  return violations;
}

export function canBook(args: CanBookArgs): boolean {
  return getBookingViolations(args).length === 0;
}
