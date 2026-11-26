export default {
  NOW: 540,
  MAX_DURATION: 120,
  bookings: [{ start: 600, end: 660 }],

  toMinutes(text) {
    const m = /^(\d{1,2}):(\d{2})$/.exec(String(text || '').trim());
    if (!m) return null;
    const h = Number(m[1]);
    const min = Number(m[2]);
    if (h > 23 || min > 59) return null;
    return h * 60 + min;
  },

  label(minutes) {
    return String(Math.floor(minutes / 60)).padStart(2, '0') + ':' + String(minutes % 60).padStart(2, '0');
  },

  check(startText, durationText, blocked) {
    const start = this.toMinutes(startText);
    const durationString = String(durationText ?? '').trim();
    const duration = /^-?\d+$/.test(durationString) ? Number(durationString) : null;
    if (start === null || duration === null) {
      return { available: false, reasonCode: 'INVALID_INPUT', message: 'Enter the start time as HH:MM and the duration as whole minutes.' };
    }
    if (start <= this.NOW) {
      return { available: false, reasonCode: 'PAST_START', message: 'Start time must be after the current time (' + this.label(this.NOW) + ').' };
    }
    if (duration <= 0 || duration > this.MAX_DURATION) {
      return { available: false, reasonCode: 'INVALID_DURATION', message: 'Duration must be between 1 and ' + this.MAX_DURATION + ' minutes.' };
    }
    const end = start + duration;
    if (end > 1440) {
      return { available: false, reasonCode: 'ENDS_AFTER_MIDNIGHT', message: 'The booking must end by 24:00.' };
    }
    if (blocked) {
      return { available: false, reasonCode: 'ROOM_BLOCKED', message: 'The room is blocked and cannot be booked.' };
    }
    const conflict = this.bookings.find((b) => start < b.end && b.start < end);
    if (conflict) {
      return { available: false, reasonCode: 'OVERLAP', message: 'Overlaps the existing booking ' + this.label(conflict.start) + '–' + this.label(conflict.end) + '.' };
    }
    return { available: true, reasonCode: 'OK', message: 'Available: the room is free from ' + this.label(start) + ' to ' + this.label(end) + '.' };
  },
};
