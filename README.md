# Software Engineering — Assignment #06

**Student:** Nurassyl Turarbek (ID 24B032077), group: Wednesday 08:00–11:00
**Application:** Student Event Organizer. The feature is **event sign-up**: a student registers for an event that has a seat limit.
**Data:** all data is fictional (`example.edu` addresses). There are no real people, credentials or payments.

The same feature is built twice with the same contract:

| Folder | Approach |
|---|---|
| `code-based/` | Node.js 22 (built-in modules only, **0 dependencies**) and an HTML/JS UI |
| `lowcode/userdir/` | Node-RED 4.1 visual flow (`flows.json` export) and a FlowFuse Dashboard 2 form |
| `tests/` | common black-box suite (15 cases), DAST checks, race-condition repeat test |
| `evidence/` | raw outputs: test runs, audits, screenshots, time log |

## Run the code-based version
```bash
cd code-based
npm test          # 16 unit + HTTP tests
npm start         # http://127.0.0.1:3000
```

## Run the low-code version
```bash
npm install -g node-red@4                  # or use npx
cd lowcode/userdir && npm install          # installs @flowfuse/node-red-dashboard
node-red -u . -s settings.js               # API: http://127.0.0.1:1880/api/...  UI: /dashboard/signup
```
By default the editor is **disabled**. To open it, provide a bcrypt hash of your own password (the hash is never committed):
```bash
NR_ADMIN_HASH=$(node -e "console.log(require('bcryptjs').hashSync(process.argv[1],8))" 'your-password') node-red -u . -s settings.js
```

## Run the shared tests (from the repo root)
```bash
node tests/shared-suite.mjs code      # starts a fresh server for every case
node tests/shared-suite.mjs lowcode
node tests/race-repeat.mjs 10 label   # repeats T15 (5 simultaneous sign-ups) on the low-code server
```

## API contract (identical in both)
`POST /api/register` with `{ "eventId": "EV-01", "name": "Nurlan Bek", "email": "nurlan@example.edu" }`

| Status | code | When |
|---|---|---|
| 201 | REGISTERED | valid input, event exists and is open, e-mail is new, a seat is free |
| 400 | INVALID_INPUT / INVALID_NAME / INVALID_EMAIL | validation failed, or the JSON is malformed |
| 404 | EVENT_NOT_FOUND | unknown event |
| 409 | EVENT_CLOSED / ALREADY_REGISTERED / EVENT_FULL | business rule (the duplicate check runs before the capacity check) |
| 413 / 415 | PAYLOAD_TOO_LARGE / UNSUPPORTED_MEDIA_TYPE | body > 10 KB / not `application/json` |

`GET /api/events` returns the public list (id, title, capacity, status, seatsLeft) and never returns names or e-mails.

## Versions (git tags)
`code-v1`: code-based version before review. `lowcode-v1`: low-code version before fixes. `v2`: after the agentic review fixes and the low-code hardening.
