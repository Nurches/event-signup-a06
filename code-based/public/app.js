'use strict';
// UI layer: collects input, calls the API, renders output with textContent only (no innerHTML).

const form = document.getElementById('signup');
const select = document.getElementById('eventId');
const resultBox = document.getElementById('result');
const tbody = document.getElementById('events');
const button = document.getElementById('submit');

function cell(text) {
  const td = document.createElement('td');
  td.textContent = String(text);
  return td;
}

function showResult(ok, text) {
  resultBox.hidden = false;
  resultBox.className = ok ? 'ok' : 'err';
  resultBox.textContent = text;
}

async function loadEvents() {
  try {
    const res = await fetch('/api/events');
    const data = await res.json();
    const selected = select.value;
    select.replaceChildren();
    tbody.replaceChildren();
    for (const ev of data.events) {
      const opt = document.createElement('option');
      opt.value = ev.id;
      opt.textContent = `${ev.id} — ${ev.title}`;
      select.append(opt);
      const tr = document.createElement('tr');
      tr.append(cell(ev.id), cell(ev.title), cell(ev.status), cell(ev.seatsLeft));
      tbody.append(tr);
    }
    if (selected) select.value = selected;
  } catch {
    showResult(false, 'Could not load events. The service may be unavailable.');
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  button.disabled = true; // prevents accidental double submit
  const payload = {
    eventId: select.value,
    name: form.elements.name.value,
    email: form.elements.email.value,
  };
  try {
    const res = await fetch('/api/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    const extra = data.ok ? ` Registration ID: ${data.registrationId}. Seats left: ${data.seatsLeft}.` : '';
    showResult(data.ok, `${data.message}${extra}`);
  } catch {
    showResult(false, 'Service unavailable. Please try again later.');
  } finally {
    button.disabled = false;
    loadEvents();
  }
});

loadEvents();
