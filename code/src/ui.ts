// 3. Display: reads the form, calls checkRequest, renders the result. No booking rules here.
import { checkRequest, label, ROOM } from './contract';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const form = $<HTMLFormElement>('check-form');
const start = $<HTMLInputElement>('start');
const duration = $<HTMLInputElement>('duration');
const blocked = $<HTMLInputElement>('blocked');
const result = $<HTMLElement>('result');
const bookingsOut = $<HTMLElement>('bookings');

function renderBookings() {
  bookingsOut.textContent = ROOM.bookings.map((b) => `${label(b.start)}–${label(b.end)}`).join(', ');
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  const r = checkRequest({ startTime: start.value, duration: duration.value, blocked: blocked.checked });
  result.hidden = false;
  result.dataset.state = r.available ? 'ok' : 'bad';
  $('result-title').textContent = r.available ? 'Available' : 'Unavailable';
  $('result-code').textContent = r.reasonCode;
  $('result-message').textContent = r.message;
  renderBookings();
});

form.addEventListener('input', () => {
  result.hidden = true;
});

renderBookings();
