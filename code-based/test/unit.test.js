'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { validateRegistration } = require('../src/validation');
const { register, publicEvents } = require('../src/registration');
const { createStore } = require('../src/data');

const ok = (eventId, name, email) => validateRegistration({ eventId, name, email }).value;

test('validation: trims and lowercases e-mail, normalises event id', () => {
  assert.deepEqual(ok(' ev-01 ', '  Nurlan   Bek ', ' Nurlan@Example.EDU '), {
    eventId: 'EV-01', name: 'Nurlan Bek', email: 'nurlan@example.edu',
  });
});

test('validation: name length boundaries 2 and 50 accepted, 1 and 51 rejected', () => {
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'Al', email: 'a@example.edu' }).ok, true);
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'A'.repeat(50), email: 'a@example.edu' }).ok, true);
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'A', email: 'a@example.edu' }).code, 'INVALID_NAME');
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'A'.repeat(51), email: 'a@example.edu' }).code, 'INVALID_NAME');
});

test('validation: Cyrillic and Kazakh letters are accepted in names', () => {
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'Әлия Қасым', email: 'a@example.edu' }).ok, true);
});

test('validation: markup and missing fields are rejected', () => {
  assert.equal(validateRegistration({ eventId: 'EV-01', name: '<img src=x onerror=alert(1)>', email: 'a@example.edu' }).code, 'INVALID_NAME');
  assert.equal(validateRegistration({ name: 'Al', email: 'a@example.edu' }).code, 'INVALID_INPUT');
  assert.equal(validateRegistration(null).code, 'INVALID_INPUT');
  assert.equal(validateRegistration([]).code, 'INVALID_INPUT');
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'Al', email: 'nurlan@' }).code, 'INVALID_EMAIL');
});

test('register: success decrements seats and returns sequential id', () => {
  const store = createStore();
  const r = register(store, ok('EV-01', 'Nurlan Bek', 'nurlan@example.edu'));
  assert.equal(r.status, 201);
  assert.equal(r.body.registrationId, 'EV-01-002');
  assert.equal(r.body.seatsLeft, 1);
});

test('register: duplicate is reported before capacity', () => {
  const store = createStore();
  const r = register(store, ok('EV-02', 'Daniyar Serik', 'daniyar@example.edu'));
  assert.equal(r.body.code, 'ALREADY_REGISTERED');
});

test('register: full, closed and unknown events do not change state', () => {
  const store = createStore();
  const before = JSON.stringify(publicEvents(store));
  assert.equal(register(store, ok('EV-02', 'New Person', 'new@example.edu')).body.code, 'EVENT_FULL');
  assert.equal(register(store, ok('EV-03', 'New Person', 'new@example.edu')).body.code, 'EVENT_CLOSED');
  assert.equal(register(store, ok('EV-99', 'New Person', 'new@example.edu')).status, 404);
  assert.equal(JSON.stringify(publicEvents(store)), before);
});

test('register: capacity is never exceeded', () => {
  const store = createStore();
  for (let i = 0; i < 10; i++) register(store, ok('EV-01', 'Person', `p${i}@example.edu`));
  assert.equal(store.getEvent('EV-01').registrations.length, 3);
});

test('publicEvents never exposes e-mails or names', () => {
  const text = JSON.stringify(publicEvents(createStore()));
  assert.equal(text.includes('@'), false);
  assert.equal(text.includes('Aigerim'), false);
});

test('R4: symbols inside the letter ranges and trailing punctuation are rejected', () => {
  for (const n of ['A×B', 'A÷B', 'A҉҉҉', 'A.-.-', 'Al-']) {
    assert.equal(validateRegistration({ eventId: 'EV-01', name: n, email: 'a@example.edu' }).code, 'INVALID_NAME', n);
  }
  assert.equal(validateRegistration({ eventId: 'EV-01', name: "O'Neil-Smith Jr.", email: 'a@example.edu' }).ok, true);
});

test('R5: e-mail with empty domain label is rejected; boundary 100/101 characters', () => {
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'Al', email: 'a@b..c' }).code, 'INVALID_EMAIL');
  const local = (n) => 'a'.repeat(n - '@example.edu'.length) + '@example.edu';
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'Al', email: local(100) }).ok, true);
  assert.equal(validateRegistration({ eventId: 'EV-01', name: 'Al', email: local(101) }).code, 'INVALID_EMAIL');
});
