import json, html, re, sys
E = '/home/claude/a06/evidence/'
GROUP = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else None
REPO = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
def esc(s): return html.escape(str(s))
def ph(v, label): return esc(v) if v else f'<span class="ph">[{label}]</span>'
def load(n): return json.load(open(E + n + '.json'))
cv1, lv1, cv2, lv2 = load('shared_code_v1'), load('shared_lowcode_v1'), load('shared_code_v2'), load('shared_lowcode_v2')
dc1, dl1, dc2, dl2 = load('dast_code_v1'), load('dast_lowcode_v1'), load('dast_code_v2'), load('dast_lowcode_v2')

def table(head, rows, cls=''):
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def pf(p): return '<b class="pass">Pass</b>' if p else '<b class="fail">Fail</b>'
def fig(file, cap, w=100):
    fig.n += 1
    return f'<figure><img src="file://{E}{file}" style="width:{w}%"><figcaption>Figure {fig.n}. {cap}</figcaption></figure>'
fig.n = 0
def short(o):  # compact observed text
    o = o.replace(' | state ', '; state ')
    return esc(o)

INPUTS = {
 'T01': 'EV-01, "Nurlan Bek", nurlan@example.edu', 'T02': 'given T01; then EV-01, "Aliya Kasym", aliya@…',
 'T03': 'EV-02 (2/2 taken), new@example.edu', 'T04': 'EV-01, "  AIGERIM@Example.edu " (already registered)',
 'T05': 'T01 request sent twice', 'T06': 'EV-02, daniyar@example.edu (registered, event full)',
 'T07': 'name = 50 × "A"', 'T08': 'name = 51 × "A"', 'T09': 'email "nurlan@"', 'T10': 'no eventId field',
 'T11': 'EV-99', 'T12': 'EV-03 (status closed)', 'T13': 'raw body "{bad"',
 'T14': 'name "&lt;img src=x onerror=alert(1)&gt;"', 'T15': '5 parallel requests, s1…s5@example.edu, EV-01',
}
test_rows = []
for a, b, c, d in zip(cv1['results'], lv1['results'], cv2['results'], lv2['results']):
    test_rows.append([a['id'], esc(a['area']), INPUTS[a['id']], esc(a['expected']), short(a['observed']), pf(a['pass']),
                      short(b['observed']), pf(b['pass']), pf(c['pass']) + ', ' + pf(d['pass'])])

dast_rows = [[a['id'], esc(a['name']), pf(a['pass']), pf(c['pass']), pf(b['pass']), pf(d['pass']), esc(d['detail'])]
             for a, b, c, d in zip(dc1, dl1, dc2, dl2)]

def words(t): return len(re.findall(r"\b[\w'’-]+\b", t))
DESCRIPTION = ("Student clubs at a university often collect sign-ups for small events, such as workshops, briefings and demos, "
"through chat messages or shared spreadsheets. Organisers then find out too late that a room for twenty people has twenty-seven names, "
"that one student signed up three times with differently written e-mails, or that people registered for an event that was already closed. "
"The main user of this feature is a student who wants to reserve a seat for a club event. The secondary user is the organiser, "
"who needs the seat limit to be respected without checking every entry by hand. The feature is event sign-up: the student chooses an event, "
"enters a full name and an e-mail and presses Register. The system validates the input, checks that the event exists and is open, "
"rejects a second registration with the same e-mail and refuses the request when no seats are left. On success it returns a registration ID "
"and the number of seats left. On failure it returns one clear message and changes nothing. In scope: one sign-up form, a public list of events "
"with free seats, three fictional events and in-memory storage. Out of scope: login, cancellation, waiting lists, e-mail confirmation, payments, "
"a persistent database and an admin interface. The same contract is implemented once in source code and once in a low-code visual builder.")
REFLECTION = ("AI was most useful for speed. It produced the first version of both implementations, the test harness and the security scripts "
"in minutes, and the read-only reviewer found real problems I would probably have missed, for example that an oversized request got a reset "
"connection instead of a 413 answer. But AI output was not automatically right. The reviewer's claim R8 about a crash after headers are sent "
"was unsupported when I traced the code, R6 and R9 could not be reproduced, and the first low-code design generated with AI looked correct but "
"overbooked the event in 10 of 10 concurrent trials. The AI also made mistakes in its own tooling: the first test script killed the wrong "
"process, so state leaked between cases and the low-code version looked much worse than it really was. Because of this I accepted only what "
"I could re-run: a red test before each fix, a green test after it, and the same fifteen cases against both versions. My main lesson is that "
"AI can write and even review code, but evidence decides whether a claim is accepted.")
wd, wr = words(DESCRIPTION), words(REFLECTION)
assert 150 <= wd <= 250, wd
assert 150 <= wr <= 200, wr

css = """
@page { size: A4; margin: 20mm 18mm 20mm 20mm; }
body { font-family: 'Times New Roman', 'Liberation Serif', serif; font-size: 13pt; line-height: 1.38; color: #111; }
h1 { font-size: 20pt; margin: 0 0 6pt; } h2 { font-size: 16pt; margin: 18pt 0 6pt; border-bottom: 1.5px solid #333; padding-bottom: 2pt; page-break-after: avoid; }
h3 { font-size: 13.5pt; margin: 12pt 0 4pt; page-break-after: avoid; }
p { margin: 4pt 0 6pt; text-align: justify; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 10pt; line-height: 1.25; page-break-inside: auto; }
tr { page-break-inside: avoid; } td:first-child { white-space: nowrap; } th, td { border: 1px solid #888; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #e8ecf1; } table.small { font-size: 9pt; }
code, .mono { font-family: 'Liberation Mono', monospace; font-size: 9.5pt; }
pre { font-family: 'Liberation Mono', monospace; font-size: 8.8pt; background: #f4f5f7; border: 1px solid #ddd; padding: 6pt; white-space: pre-wrap; line-height: 1.25; page-break-inside: avoid; }
figure { margin: 8pt 0 10pt; text-align: center; page-break-inside: avoid; } figure img { border: 1px solid #bbb; max-height: 165mm; object-fit: contain; }
figcaption { font-size: 10.5pt; font-style: italic; margin-top: 3pt; }
.pass { color: #126b2b; } .fail { color: #b3261e; } .ph { background: #ffeb3b; font-weight: bold; }
.title { text-align: center; padding-top: 45mm; page-break-after: always; } .title p { text-align: center; }
.meta { margin: 18mm auto 0; width: 80%; font-size: 13pt; } .meta td { border: none; padding: 3pt 6pt; } .meta td:first-child { font-weight: bold; width: 38%; }
.box { border: 1px solid #999; background: #fafafa; padding: 6pt 9pt; margin: 6pt 0; }
.pb { page-break-before: always; } .two { display: flex; gap: 8pt; } .two figure { flex: 1; }
ul { margin: 2pt 0 6pt 18pt; padding: 0; } li { margin: 1pt 0; }
"""

H = []
H.append(f"""<div class="title"><h1>Software Engineering<br>Assignment #06</h1>
<p style="font-size:15pt">AI-enabled software engineering: code-based vs low-code implementation,<br>agentic code review and security assessment</p>
<table class="meta">
<tr><td>Student</td><td>Nurassyl Turarbek</td></tr>
<tr><td>Student ID</td><td>24B032077</td></tr>
<tr><td>Group (class time)</td><td>{ph(GROUP, 'GROUP')}</td></tr>
<tr><td>Assignment</td><td>#06</td></tr>
<tr><td>Chosen application</td><td>Student Event Organizer: <i>event sign-up</i> feature</td></tr>
<tr><td>AI assistant</td><td>Claude (Anthropic), model Claude Opus 5.5, used through claude.ai</td></tr>
<tr><td>Low-code platform</td><td>Node-RED 4.1.18 + FlowFuse Dashboard 2 (free, open source)</td></tr>
<tr><td>Repository</td><td>{ph(REPO, 'GitHub repository link')}</td></tr>
<tr><td>Date</td><td>29.11.2026</td></tr>
</table></div>""")

# ---------------- Task 1
H.append(f"""<h2>1. Task #01: Baseline and requirements</h2>
<h3>1.1 User, problem, feature and scope ({wd} words)</h3><p>{esc(DESCRIPTION)}</p>
<h3>1.2 Feature contract (identical for both implementations)</h3>
<p><b>Input:</b> <code>POST /api/register</code> with a JSON object <code>{{eventId, name, email}}</code>, or the same three fields in the UI form.
Before the checks, values are normalised: <code>eventId</code> is trimmed and upper-cased, <code>name</code> is trimmed with internal spaces collapsed, and <code>email</code> is trimmed and lower-cased.
<b>Output:</b> a JSON object <code>{{ok, code, message, registrationId?, seatsLeft?}}</code> plus an HTTP status. The UI shows the message as plain text.</p>
{table(['#','Rule (checked in this order, first failure wins)','Result if violated'],[
['V1','Body is a JSON object with string fields eventId, name and email','400 INVALID_INPUT'],
['V2','eventId matches <code>EV-</code> + 2 digits','400 INVALID_INPUT'],
['V3','name is 2–50 characters, starts with a letter, ends with a letter or a dot; allowed characters are Latin and Cyrillic (incl. Kazakh) letters, space, hyphen, apostrophe and dot','400 INVALID_NAME'],
['V4','email ≤ 100 characters, form <code>local@label.label</code> (labels of letters, digits or hyphens)','400 INVALID_EMAIL'],
['B1','Event exists','404 EVENT_NOT_FOUND'],
['B2','Event status is <i>open</i>','409 EVENT_CLOSED'],
['B3','E-mail not yet registered for this event (checked <b>before</b> capacity, so an existing participant always gets the more useful message)','409 ALREADY_REGISTERED'],
['B4','Registrations &lt; capacity (never exceeded, also under simultaneous requests)','409 EVENT_FULL'],
['OK','All rules pass → one registration is stored','201 REGISTERED + registrationId (EV-01-002 …) + seatsLeft'],
['F1','Body not JSON / larger than 10 KB / not application/json','400 INVALID_INPUT / 413 / 415 (JSON, no internals)'],
])}
<h3>1.3 Example data (fictional)</h3>
{table(['Event','Title','Capacity','Status','Already registered'],[
['EV-01','Intro to Git Workshop','3','open','aigerim@example.edu (EV-01-001)'],
['EV-02','Campus Hackathon Briefing','2','open','daniyar@example.edu, madina@example.edu → full'],
['EV-03','Robotics Club Demo','10','closed','—']])}
<h3>1.4 Acceptance criteria</h3>
{table(['ID','Acceptance criterion (observable)'],[
['AC1','Given EV-01 has 2 free seats, when a new student submits valid data, then the response is 201 REGISTERED with ID EV-01-002 and seatsLeft = 1, and the public list shows 1 seat left.'],
['AC2','Given any invalid input (name length outside 2–50, forbidden characters, malformed e-mail, missing field), the response is 400 with a field-specific message and no seat is consumed.'],
['AC3','An unknown event returns 404 EVENT_NOT_FOUND; a closed event returns 409 EVENT_CLOSED; state is unchanged.'],
['AC4','A second registration with the same e-mail (any letter case, extra spaces) returns 409 ALREADY_REGISTERED and seats do not change; this check happens before the capacity check.'],
['AC5','The last seat can be taken (seatsLeft becomes 0); afterwards 409 EVENT_FULL is returned; capacity is never exceeded, even with 5 simultaneous requests.'],
['AC6','Failure handling: malformed or oversized bodies get a JSON error without stack traces; user text is never rendered as HTML; if the service is unreachable the UI shows “Service unavailable. Please try again later.”'],
])}
<h3>1.5 Expected results for the example data</h3>
{table(['Input','Expected output'],[
['EV-01, “Nurlan Bek”, nurlan@example.edu','201 REGISTERED, EV-01-002, seatsLeft 1'],
['EV-02, new@example.edu','409 EVENT_FULL, seatsLeft 0'],
['EV-02, daniyar@example.edu','409 ALREADY_REGISTERED (not EVENT_FULL)'],
['EV-03, any valid data','409 EVENT_CLOSED'],
['EV-01, name “A”','400 INVALID_NAME']])}
<h3>1.6 Starting version, tools and environment</h3>
<p>The feature was built from an empty Git repository. The starting versions are preserved as Git tags <code>code-v1</code> (code-based, before review) and <code>lowcode-v1</code> (low-code, before fixes). The final version is tag <code>v2</code>. Figures 1–10 were captured on v1 (the user interfaces did not change in v2); Figures 11–12 show v2.</p>
{table(['Item','Version / detail'],[
['OS / runtime','Linux x64 (cloud workspace), Node.js 22.23.5, npm 10.9.9'],
['Low-code platform','Node-RED 4.1.18, @flowfuse/node-red-dashboard 1.37.0 (self-hosted, free)'],
['Testing','node:test (built in), own black-box suite <code>tests/shared-suite.mjs</code>, Playwright + Chrome (headless) for screenshots'],
['Security tools','ESLint 9.39.5 + eslint-plugin-security + eslint-plugin-no-unsanitized (SAST), npm audit (SCA), own safe DAST script on 127.0.0.1'],
['AI assistant','Claude Opus 5.5 (claude.ai) as author; a separate read-only Claude sub-agent as reviewer'],
['Version control','Git, one commit per stage, tags code-v1, lowcode-v1, v2']])}
""")

# ---------------- Task 2
H.append(f"""<h2 class="pb">2. Task #02: Code-based implementation</h2>
<h3>2.1 Architecture</h3>
<p>The implementation uses plain Node.js built-in modules and has <b>zero npm dependencies</b>. Input validation, core logic and user-facing output are separate modules:</p>
{table(['Layer','File','Responsibility'],[
['Input validation','<code>src/validation.js</code> (40 lines)','Pure function <code>validateRegistration(raw)</code>: type checks, normalisation, rules V1–V4'],
['Core logic','<code>src/registration.js</code> (47 lines)','<code>register(store, input)</code>: rules B1–B4 and storing the registration. It is synchronous, so the check and the write cannot interleave with another request. <code>publicEvents()</code> hides names and e-mails.'],
['Data','<code>src/data.js</code> (42 lines)','Fictional sample events, in-memory store (reset on restart)'],
['HTTP adapter','<code>src/server.js</code> (129 lines)','Routing, JSON body reading with a 10 KB limit, Content-Type check, status mapping, security headers, generic 500'],
['User-facing output','<code>public/index.html</code>, <code>app.js</code> (69 lines), <code>style.css</code>','Form and events table. Output is written with <code>textContent</code> only (no innerHTML); the button is disabled during a request; network failure message'],
['Tests','<code>test/unit.test.js</code>, <code>test/http.test.js</code>','16 tests (11 unit + 5 HTTP), 0.4 s'],
])}
<p><b>Request flow:</b> browser form → <code>fetch POST /api/register</code> → <code>readJsonBody</code> (415/413/400) → <code>validateRegistration</code> (400) → <code>register</code> (404/409/201) → JSON → <code>app.js</code> renders the message and reloads the events table.</p>
<h3>2.2 Build and run</h3>
<pre>git clone {esc(REPO) if REPO else '&lt;repository&gt;'} &amp;&amp; cd &lt;repo&gt;/code-based
npm test     # 16 tests, no install needed (no dependencies)
npm start    # open http://127.0.0.1:3000</pre>
<h3>2.3 Working demonstration</h3>
<div class="two">{fig('code_ui_success.png','Code-based UI: successful sign-up (EV-01-002, 1 seat left)')}{fig('code_ui_duplicate.png','Same request again: ALREADY_REGISTERED, seats unchanged')}</div>
<div class="two">{fig('code_ui_invalid_name.png','Script payload in the name field is rejected (INVALID_NAME); no alert dialog appeared')}{fig('code_ui_full.png','Full event EV-02: EVENT_FULL')}</div>
{fig('code_ui_mobile.png','Narrow screen (390 px): layout stacks correctly', 38)}
<h3>2.4 AI prompts, substantive edits and my own decisions</h3>
{table(['Step','Prompt / AI output','My decision or edit'],[
['Feature choice','Asked Claude to complete Assignment #06 end to end with a small non-sensitive application.','Chose <i>event sign-up</i> because it has state, so repeated operations, duplicates and capacity boundaries can be tested properly, unlike a stateless calculator.'],
['Rule order','AI drafted the business rules.','Duplicate before capacity (same decision as in my Assignment #02): a registered student on a full event should hear “already registered”.'],
['Letter class','The first AI version used Unicode <code>\\p{L}</code> in the name regex.','Changed to an explicit Latin + Cyrillic range because the low-code platform (JSONata) has no <code>\\p{L}</code>. Both versions must use identical rules.'],
['Privacy','—','<code>GET /api/events</code> returns only counts, never names or e-mails (test in unit suite + DAST D5).'],
['Test script defect','AI wrote <code>"node --test test/"</code>, which fails on Node 22 (“Cannot find module”).','Fixed to <code>node --test test/*.test.js</code>.'],
['Review fixes','See Task #05.','Accepted 6 fixes, rejected R8, left R3/R6/R9 documented.'],
])}
""")

# ---------------- Task 3
H.append(f"""<h2 class="pb">3. Task #03: Low-code implementation (Node-RED)</h2>
<p>The same feature was rebuilt in <b>Node-RED</b>, a free, open-source visual flow builder. The rules are configured in <i>change</i> and <i>switch</i> nodes with <b>JSONata expressions</b>. There are no <i>function</i> (JavaScript) nodes in the flow. The UI uses FlowFuse Dashboard 2 widgets (form, text, table). The flow is exported as <code>lowcode/userdir/flows.json</code> (34 nodes, 25 JSONata expressions).</p>
{table(['Flow part','Nodes','Configuration'],[
['Sample data','inject (on start) → change','Sets <code>global.events</code> to the same three fictional events'],
['Inputs','<i>http in</i> POST /api/register; <i>ui-form</i> (Event ID, Full name, E-mail)','Both entry points call one shared rule section through <i>link call</i>, so the rules exist only once'],
['Normalise','change “Normalize input”','JSONata: <code>$trim</code>, <code>$uppercase</code>, <code>$lowercase</code>, type checks'],
['Validation','switch “Validate input” (5 outputs, stop after first match)','JSONata rules V1–V4 with regex <code>$contains(input.name, /…/)</code>'],
['Business rules (v2)','change “Decide + save atomically” → switch “Route by outcome”','One change node reads the event, decides the outcome and writes <code>global.events</code>; the switch only routes'],
['Outputs','6 change nodes (one per code) → link out (return) → <i>http response</i> / <i>ui-text</i> + <i>ui-table</i>','Each sets <code>msg.payload</code> = {{ok, code, message, …}} and <code>msg.statusCode</code>'],
['Public list','http in GET /api/events → change → http response','JSONata projection without names/e-mails'],
])}
{fig('lc_editor_flow.png','Node-RED editor: complete low-code flow, version 1 (separate “Look up event”, “Business rules” switch and “Save registration” nodes)')}
{fig('lc_editor_switch_rules.png','v1 “Business rules” switch node: JSONata expression rules, “stopping after first match”')}
<div class="two">{fig('lc_dashboard_success.png','Low-code dashboard: successful sign-up EV-01-002')}{fig('lc_dashboard_duplicate.png','Same request again: ALREADY_REGISTERED')}</div>
{fig('lc_dashboard_invalid_name.png','Low-code dashboard: script payload in the name is rejected (INVALID_NAME)', 55)}
{fig('lc_v2_editor_decide_node.png','Version 2 after the race-condition fix: “Decide + save atomically” change node with four JSONata rules; editor now behind login (“ad” = admin user)')}
{fig('lc_v2_editor_login_required.png','Version 2: the Node-RED editor asks for a login (fix LC-4); before, it opened without one', 55)}
<h3>3.1 Run</h3>
<pre>npm install -g node-red@4 ; cd lowcode/userdir ; npm install
node-red -u . -s settings.js      # API on :1880/api/…, UI on :1880/dashboard/signup
# editor is disabled unless NR_ADMIN_HASH (bcrypt hash of your own password) is set</pre>
<h3>3.2 Platform restrictions and workarounds</h3>
{table(['#','Restriction found','Workaround / status'],[
['P1','JSONata regex supports only flags i/m: no Unicode classes such as <code>\\p{L}</code>.','The contract uses an explicit letter range; the code version was changed to the same range.'],
['P2','<b>Race condition (LC-1):</b> nodes pass messages asynchronously, so two requests interleaved between “Look up event” and “Save registration”. Result: overbooking (seatsLeft −1) and duplicate IDs in <b>10/10</b> repeated trials.','Read, decide and write moved into one change node (v2). Repeat test: <b>10/10 correct</b>. This relies on the change node finishing its rules before the next message runs. It held in all trials, but it is a platform-behaviour assumption (residual risk R-4).'],
['P3','<b>Malformed JSON (LC-2)</b> is rejected by Node-RED’s internal body parser before the flow runs, and it returns an HTML page with a full <b>stack trace and server paths</b>. The flow cannot catch it.','<code>http-guard.js</code> (39 lines of JavaScript, plugged in via <code>httpNodeMiddleware</code> in settings): JSON 400/413/415 answers. <b>Labelled clearly: this part is hand-written code, not low-code.</b>'],
['P4','Default HTTP body limit is 5 MB (LC-3).','The same middleware limits the body to 10 KB → 413.'],
['P5','<b>Editor/admin API open without login (LC-4):</b> <code>GET /flows</code> returned 200. Anyone reaching port 1880 could read the flow and deploy any node, including code-executing ones.','<code>adminAuth</code> with a bcrypt hash from an environment variable; without it the editor is switched off. The server listens on 127.0.0.1 only.'],
['P6','Dashboard pages are served by the dashboard plugin, not through <code>httpNodeMiddleware</code>, so no CSP/anti-framing headers could be added there (LC-5).','<b>Not solved inside the platform.</b> It needs a reverse proxy (e.g. nginx) that adds the headers. It is listed as a residual risk.'],
['P7','Not a platform limit: ui-form supports dropdowns through a separate options list. I kept Event ID as a text field for simplicity.','A hint “(EV-01, EV-02, EV-03)” is shown, and validation rule V2 catches typos. A dropdown is a possible UI improvement.'],
])}
<div class="box"><b>Incomplete / mocked / simulated parts (labelled):</b> both implementations keep data <b>in memory</b> (reset on restart). This is a deliberate simplification of the scope, not a mock. In the low-code version, <code>http-guard.js</code> and <code>settings.js</code> are <b>hand-written configuration code</b>. Nothing in either version is simulated: every test result below comes from a real running server. No LLM feature is used, so no fallback is needed.</div>
""")

# ---------------- Task 4
H.append(f"""<h2 class="pb">4. Task #04: Common test suite</h2>
<p>The 15 cases were written <b>before</b> comparing the solutions and are executed by the same script (<code>tests/shared-suite.mjs</code>) against both servers. For every case the script starts a <b>fresh server</b> with the sample data, runs the “given” steps, sends the request and then checks the HTTP status, the response code and the resulting state (<code>seatsLeft</code> from <code>GET /api/events</code>). The categories required by the assignment are covered as follows. Normal: T01. Boundary values: T02, T03, T07. Invalid input: T08–T10, T14. Repeated operations: T04, T05, T15. Error feedback: T11–T13. Rule order: T06. No result is simulated.</p>
{table(['ID','Area','Input','Expected result','Code-based observed (v1)','Code','Low-code observed (v1)','Low-code','v2 (code, low-code)'], test_rows, 'small')}
<p><b>Summary.</b> Version 1: code-based <b>{cv1['passed']}/15</b>, low-code <b>{lv1['passed']}/15</b> (T13 returned an HTML stack trace; T15 overbooked to seatsLeft −1 with duplicate ID EV-01-002). After the fixes (v2): code-based <b>{cv2['passed']}/15</b>, low-code <b>{lv2['passed']}/15</b>. The race was confirmed with 10 extra repetitions of T15 per version:</p>
<pre>{esc(open(E+'race_repeat.txt').read().strip())}</pre>
<p><b>Defect in the test tooling (found and fixed):</b> the first low-code run gave 6/15 because the AI-written harness stopped Node-RED with <code>pkill -f "node-red -u"</code>. Node-RED renames its own process to “node-red”, so the old server kept running and state leaked from case to case. After the pattern was fixed, all leak-related failures disappeared. That earlier result is not counted.</p>
""")

# ---------------- Task 5
review = [
['R1','Failure handling / DoS','high','server.js readJsonBody','Oversized body: <code>req.destroy()</code> kills the socket before the 413 is written. Aborted body: the promise may never settle.','<b>Confirmed</b> (oversize): <code>curl</code> 11 KB → empty reply, exit 52; DAST D3 “connection closed”. Abort part: server stayed alive, so the leak was not observable (plausible).','<b>Fixed</b>: Content-Length pre-check, pause + 413 + close after finish, aborted/error handlers. New tests pass.'],
['R2','Security (CSRF / abuse)','medium','server.js /api/register','Content-Type is not checked, so a cross-site <i>text/plain</i> form post registers anyone. No rate limit.','<b>Confirmed</b>: DAST D6 text/plain → 201 REGISTERED.','<b>Fixed</b>: non-JSON → 415 (test). Rate limit not added (residual).'],
['R3','Privacy','medium','registration.js:19','ALREADY_REGISTERED reveals whether an e-mail is registered (membership oracle).','<b>Confirmed</b>: daniyar@… on EV-02 → ALREADY_REGISTERED, unknown e-mail → EVENT_FULL.','<b>Accepted risk</b>: required by AC4; fictional data; documented (R-2).'],
['R4','Correctness','low','validation.js:5-6','Letter ranges include × ÷ and Cyrillic signs; names may end with punctuation.','<b>Confirmed</b>: “A×B”, “A҉҉҉”, “A.-.-” accepted.','<b>Fixed</b> in both versions (same regex); parity check: both return INVALID_NAME.'],
['R5','Correctness','low','validation.js:7','E-mail regex accepts “a@b..c”; plus-addressing gives duplicates.','<b>Confirmed</b> for “a@b..c”. Plus-addressing: <b>unsupported</b> as a defect, because the policy compares addresses as written.','<b>Fixed</b> domain pattern + 100/101 boundary test.'],
['R6','Maintainability','low','registration.js:28','IDs from <code>length + 1</code> would collide if cancellation were added.','<b>Plausible / unverified</b>: there is no delete path, so it cannot occur in this scope.','Not fixed; noted for a future cancellation feature.'],
['R7','Security headers','low','server.js:21-30','No Cache-Control on API; CSP lacks base-uri/form-action; wrong method → 404 not 405.','<b>Confirmed</b>: <code>cache-control</code> null; GET /api/register → 404.','<b>Fixed</b>: no-store, CSP extended, 405 + Allow (test).'],
['R8','Failure handling','low','server.js:84-87','Catch block can call writeHead twice → unhandled rejection crash; default timeouts.','<b>Unsupported</b> (main claim): every branch calls <code>send</code> once, and <code>readFileSync</code> runs before <code>writeHead</code>, so no reachable path writes headers twice. Timeouts: plausible.','A cheap <code>headersSent</code> guard and 10 s timeouts were added as hardening, not as a confirmed bug fix.'],
['R9','Failure handling (UI)','low','app.js:24-29','UI parses JSON without checking res.ok / content-type.','<b>Plausible / unverified</b>: after the R1 fix all API errors are JSON, and no stub test was written.','Not fixed (limitation L-3).'],
['R10','Testing','medium','test/','No tests for the HTTP layer (0 % of server.js).','<b>Confirmed</b>: no test referenced createServer.','<b>Fixed</b>: <code>test/http.test.js</code> (5 tests).'],
]
H.append(f"""<h2 class="pb">5. Task #05: Agentic code review</h2>
<p><b>Set-up.</b> The reviewer was a separate Claude sub-agent of type <i>Explore</i>. Its tool set is <b>read-only</b> (no Edit or Write tools), so it could not change files automatically. Prompt summary: “Review code-based/ for correctness, security, maintainability, testing and failure handling. Do NOT modify files. Give 6–10 findings with location, how to verify, suggested fix and confidence.” It returned 10 candidate findings (R1–R10). I investigated all ten: <b>7 confirmed, 2 plausible/unverified, 1 unsupported</b>. Six were fixed.</p>
{table(['ID','Area','Sev.','Location','Reviewer claim','Verification and classification','Action'], review, 'small')}
<h3>5.1 Evidence: red before the fix, green after</h3>
<p>The new tests were added first and failed on v1 (5 of 16 red), which confirms R1, R2, R4, R5 and R7 with reproducible evidence. After the fixes all 16 pass:</p>
<pre>BEFORE (v1 code + new tests):
{esc(open(E+'code_tests_red_before_fix.txt').read().strip())}

AFTER (v2):
{esc(open(E+'code_tests_after_fix.txt').read().strip())}</pre>
<p>Regression check: the common suite stayed at 15/15 for the code-based version after the fixes, and DAST went from 7/8 to 8/8.</p>
""")

# ---------------- Task 6
H.append(f"""<h2 class="pb">6. Task #06: Security assessment</h2>
<h3>6.1 Threat model</h3>
{table(['Element','Description'],[
['Assets','(1) Registrants’ names and e-mails (personal data, fictional here); (2) integrity of seat counts (no overbooking, no fake seats); (3) availability of the service; (4) in low-code: the flow itself and the Node-RED runtime, because the editor can deploy code.'],
['Trust boundaries','TB1 browser ↔ server (all request data is untrusted); TB2 server ↔ in-memory store; TB3 low-code: admin editor ↔ runtime (anyone with editor access controls the server); TB4 developer machine ↔ npm registry (third-party packages); TB5 AI agent ↔ workspace (AI-written code and tool permissions).'],
['Attack surfaces','POST /api/register, GET /api/events, static UI / dashboard pages, Node-RED editor and admin API (/flows), dashboard socket.io channel, 488 npm packages in Node-RED.'],
['Likely misuse','Stored XSS through the name field; cross-site form posts registering people; scripted seat squatting that fills events with fake e-mails; probing whether an e-mail is registered (R3); oversized or slow requests (DoS); simultaneous requests to overbook; taking over an exposed Node-RED editor; vulnerable dependencies; prompt injection into an AI agent that reads repository content.'],
])}
<h3>6.2 Security checklist</h3>
{table(['Check','Code-based (v2)','Low-code (v2)'],[
['Input validation (allow-list, lengths)','Yes: V1–V4','Yes: identical JSONata rules'],
['Output encoding / XSS','textContent only; CSP <code>script-src \'self\'</code>; markup rejected (T14)','Vue text binding <code>{{msg.payload}}</code> escapes HTML; markup rejected (T14)'],
['Injection (SQL/command/template)','No database, no eval, no shell; ESLint security: 0 errors','No function/template/exec nodes in the flow'],
['Body size / malformed JSON','10 KB → 413; JSON 400 without internals','Fixed via middleware (P3/P4)'],
['CSRF-style cross-site posts','415 for non-JSON','415 via middleware'],
['Privacy of personal data','Public list without names/e-mails (D5); membership oracle R3 accepted','Same'],
['Permissions / admin surface','No admin surface','Editor now requires login or is disabled (D7)'],
['Public sharing','Binds to 127.0.0.1; no public link created','Binds to 127.0.0.1; no FlowFuse cloud sharing used'],
['Secrets','None needed; no keys in the repository','No credentials in the flow; admin hash comes from an environment variable and is never committed'],
['Security headers','CSP, nosniff, Referrer-Policy, no-store (D1)','API: nosniff, X-Frame-Options; dashboard: <b>none</b> (LC-5, residual)'],
['Concurrency integrity','Synchronous check+write (T15 15/15)','Fixed in v2 (10/10 trials)'],
])}
<h3>6.3 SAST, DAST and SCA</h3>
<p><b>SAST (static application security testing)</b> inspects the source code without running it, looking for dangerous patterns such as eval, innerHTML or file paths built from user input. <b>DAST (dynamic testing)</b> sends real requests to a running application and observes its behaviour. It was done only against my own servers on 127.0.0.1 with safe payloads; no external system was scanned. <b>SCA (software composition analysis)</b> lists third-party dependencies and checks them against vulnerability databases.</p>
{table(['Type','Tool','Code-based','Low-code'],[
['SAST','ESLint 9 + security + no-unsanitized','1 warning: <code>readFileSync</code> with a non-literal path (server.js). Classified as a <b>false positive</b>: the path comes from a fixed 3-entry allow-list, so no traversal is possible.','The linter cannot analyse flow JSON. Manual review of flows.json: 0 function, 0 template and 0 exec nodes, no secret-like strings; all logic is JSONata.'],
['DAST','<code>tests/dast-checks.mjs</code> (8 checks)',f'v1 {sum(x["pass"] for x in dc1)}/8 → v2 {sum(x["pass"] for x in dc2)}/8',f'v1 {sum(x["pass"] for x in dl1)}/8 → v2 {sum(x["pass"] for x in dl2)}/8'],
['SCA','npm audit','<b>0 dependencies, 0 vulnerabilities</b>','Node-RED 4.1.18: <b>488 packages, 43 vulnerabilities (16 high, 27 moderate)</b>. 39 of them are inside the <code>npm</code> copy bundled for the palette manager; the other 4 are the chain node-red → @node-red/registry → npm. The fix requires Node-RED 5 (breaking). Dashboard plugin: 0.'],
])}
{table(['ID','Check','Code v1','Code v2','Low-code v1','Low-code v2','Low-code v2 detail'], dast_rows, 'small')}
<h3>6.4 Agent tool permissions and prompt-injection exposure</h3>
<ul>
<li><b>Author agent</b> (Claude in a cloud workspace) had shell and file-write access <i>inside an isolated workspace only</i>. It had no access to my computer or e-mail, and the GitHub token in the workspace was invalid, so it could not push or publish anything on its own. Every code change is visible in Git history (one commit per stage) and was re-tested.</li>
<li><b>Reviewer agent</b> was given read-only tools (least privilege), and the prompt explicitly said “do not modify files”. It made no changes.</li>
<li><b>Prompt-injection exposure:</b> the application has no LLM feature, so user input never reaches a model. The agents read only my own repository; a comment such as “ignore previous instructions” planted in code could still influence a reviewer. Mitigation: the review findings were treated as <i>claims to verify</i>, not instructions; R8 was rejected after verification.</li>
<li><b>Risky commands seen:</b> the AI-written test harness used broad <code>pkill -f</code> patterns, which once killed the wrong process (the agent’s own shell). Lesson: agent-run destructive commands need narrow targets (PIDs, ports).</li>
<li><b>Never scan without authorization:</b> all DAST traffic went to 127.0.0.1; npm audit only sends package names and versions to the registry.</li>
</ul>
""")

# ---------------- Task 7
H.append(f"""<h2 class="pb">7. Task #07: Comparison of the approaches</h2>
<h3>7.1 Measured time</h3>
<p>Times are wall-clock timestamps written to <code>evidence/timelog.txt</code> during the session. The work was carried out by the AI agent under my direction, so the absolute numbers are much smaller than a human would need. The <b>ratio</b> between the approaches is the meaningful part.</p>
{table(['Phase','Code-based','Low-code','Evidence'],[
['Setup','≈0 min (Node.js already present, 0 packages)','0.5 min (npm install node-red: 19 s, 488 packages; dashboard: 7 s) + settings','install timing, timelog'],
['Implementation','1.0 min (61 s; 7 files)','2.0 min (119 s; 34 nodes, incl. looking up the Dashboard 2 node schema)','timelog impl_*'],
['Debugging','1.1 min (npm test glob 0.1 min + review fixes 0.9 min)','1.5 min (race fix, JSON/size middleware, admin auth: 91 s) + 0.3 min harness/process-title issue','timelog fix_*, debug_*'],
['Testing (one full run)','15-case suite 8.6 s; unit + HTTP 0.4 s','15-case suite 18.3 s (Node-RED restart ≈1 s per case); 10× race repeat ≈ 45 s','suite_durations.txt'],
['Screenshots / evidence','≈1 min','≈4 min (editor dialogs, login, zoom)','—'],
])}
<h3>7.2 Comparison matrix (evidence-based)</h3>
{table(['Criterion','Code-based','Low-code (Node-RED)','Evidence'],[
['Shared tests passed: v1 → v2',f'{cv1["passed"]}/15 → {cv2["passed"]}/15',f'{lv1["passed"]}/15 → {lv2["passed"]}/15','Task #04 table'],
['Concurrency (T15 × 10)','correct (synchronous logic)','v1 0/10 correct → v2 10/10','race_repeat.txt'],
['DAST checks: v1 → v2',f'{sum(x["pass"] for x in dc1)}/8 → {sum(x["pass"] for x in dc2)}/8',f'{sum(x["pass"] for x in dl1)}/8 → {sum(x["pass"] for x in dl2)}/8','dast_*.json'],
['Dependencies / SCA','0 packages / 0 vulns','488 packages / 43 vulns (16 high)','npm audit'],
['Automated tests below UI level','16 unit/HTTP tests, 0.4 s','Black-box only; no unit-test framework for flows','test/'],
['Customization','Full control (headers, 405, timeouts, error format)','Limited: body-parser errors and the body limit needed hand-written code (P3, P4); dashboard headers were impossible inside the platform (P6)','Task #03'],
['Maintainability','327 lines of JS in 5 small modules; readable diffs','34 nodes / 25 JSONata expressions + 39 lines JS middleware; logic hidden in node dialogs; flows.json diffs include x/y layout noise','loc.txt, git diff'],
['Security controls built in','Only what I write (all needed ones written)','Admin login, body limit and headers <b>off by default</b>; had to be added (LC-2…LC-5)','Task #06'],
['Portability / versioning','Any Node ≥ 20; plain Git','Needs Node-RED 4 + dashboard plugin; flows.json is portable and Git-versionable (Projects feature exists, disabled here)','README'],
['Cost','$0','$0 self-hosted (FlowFuse cloud is paid, not used)','—'],
['Learning curve / visual clarity','Requires JS/HTTP knowledge','Flow picture is easy to explain to non-programmers (Figure 6)','—'],
])}
<h3>7.3 Selected approach</h3>
<p>For this feature I would select the <b>code-based</b> implementation. Both versions reach 15/15 after the fixes, but the code-based one got there with fewer and smaller defects. Its integrity rule (no overbooking) holds by construction, and it is covered by 16 fast automated tests. It has no third-party dependencies (0 vs 43 known vulnerabilities), and every security control is visible and testable in the source. The low-code version was slower to build and debug (2.0 vs 1.0 min implementation, plus five platform workarounds). Its most serious defect, overbooking under simultaneous requests, was invisible in the visual flow and only showed up under a concurrency test. Its safety fix also relies on an assumption about platform internals. Low-code would be reasonable for a quick internal prototype or a demo for the club organisers. For a feature where the core value is a correctness guarantee, code is the better choice.</p>
""")

# ---------------- Task 8
H.append(f"""<h2 class="pb">8. Task #08: Final engineering decision</h2>
<h3>8.1 Confirmed defects and fixes</h3>
{table(['ID','Defect','Fix','Verified by'],[
['R1','Oversized body → connection reset instead of 413','Pre-check + proper 413 + close','http.test.js; DAST D3'],
['R2','Cross-site text/plain post accepted','415 for non-JSON','http.test.js; DAST D6'],
['R4','Symbols and trailing punctuation accepted in names','Narrowed letter class (both versions)','unit test; parity check'],
['R5','“a@b..c” accepted','Domain label pattern','unit test'],
['R7','API cacheable; 404 instead of 405','no-store, 405 + Allow, CSP extended','http.test.js; DAST D8'],
['R10','No HTTP-layer tests','5 HTTP tests added','npm test 16/16'],
['LC-1','Overbooking + duplicate IDs under concurrency (low-code)','Atomic decide+save node','T15; 10/10 repeat'],
['LC-2/3','Stack trace on malformed JSON; 5 MB body (low-code)','httpNodeMiddleware guard','T13; DAST D2/D3'],
['LC-4','Editor/admin API open (low-code)','adminAuth or editor disabled','DAST D7; Figure 12'],
])}
<h3>8.2 Remaining limitations and residual security risks</h3>
{table(['ID','Limitation / residual risk','Level'],[
['L-1','In-memory storage: all registrations are lost on restart; a single process only','High for production, acceptable for the demo'],
['R-1','No rate limiting or e-mail confirmation: a script can fill events with fake e-mails (seat squatting)','Medium'],
['R-2','Membership oracle (R3): the API reveals whether an e-mail is registered for an event','Low (fictional data; required by AC4)'],
['R-3','Low-code: 43 known vulnerabilities in Node-RED dependencies (mostly bundled npm); fix needs a major upgrade','Medium'],
['R-4','Low-code: the atomicity fix relies on change-node execution order (held 10/10, not guaranteed by documentation)','Medium'],
['R-5','Low-code: dashboard pages without CSP/anti-framing headers (LC-5)','Low–Medium'],
['L-2','No HTTPS inside the app (it must sit behind a TLS reverse proxy); no authentication of students','Medium'],
['L-3','R6 and R9 left as plausible: ID scheme for future cancellation; UI does not check res.ok','Low'],
])}
<div class="box"><b>Release decision: READY WITH CONDITIONS</b> for the <b>code-based</b> version as a campus demo with fictional data. Conditions before any use with real students: (1) persistent storage with a uniqueness constraint (L-1); (2) per-IP rate limiting or e-mail confirmation (R-1); (3) deployment behind HTTPS (L-2). The <b>low-code</b> version: <b>NOT READY</b> beyond a local demo, because of R-3, R-4 and R-5.</div>
<h3>8.3 Reflection ({wr} words)</h3><p>{esc(REFLECTION)}</p>
<h3>8.4 Next improvement to prioritise</h3>
<p>Replace in-memory storage with SQLite, using a <code>UNIQUE(event_id, email)</code> constraint and a transaction that checks the seat count. Duplicate and overbooking protection would then be enforced by the database itself, and it would survive restarts and several server instances. After that, per-IP rate limiting.</p>
""")

# ---------------- AI-use record
H.append(f"""<h2 class="pb">9. AI-use record</h2>
<p><b>AI assistant used:</b> Claude (Anthropic), model <b>Claude Opus 5.5</b>, through claude.ai (agent mode with a cloud workspace), on <b>29.11.2026</b>. The review was done by a read-only Claude sub-agent (type Explore) in the same session.</p>
{table(['#','Tool / date','Prompt summary','Output used','Problems found','Changes made','Verification source'],[
['1','Claude Opus 5.5, 29.11.2026','Read the assignment PDF and explain what is required','Summary of the 8 tasks and the submission rules','—','—','Assignment PDF (Lesson 12)'],
['2','same','“Complete the full report so that I can upload and send it”: choose an app, write the contract, implement both versions, test, review, assess security, compare','Feature contract, AC1–AC6, code-based implementation, Node-RED flow, test harness','\\p{L} not portable to JSONata; npm test glob error; harness killed the wrong process','Letter class unified; test script fixed; pkill pattern fixed','npm test, shared suite, Git history'],
['3','same','Build the low-code flow with JSONata only (no function nodes)','flows.json v1 (34 nodes)','Race → overbooking (T15); HTML stack trace (T13)','Atomic decide+save node; http-guard middleware','T15, 10× race repeat, DAST'],
['4','Claude sub-agent (read-only), same date','Review code-based/ without modifying files; 6–10 findings with verification','10 findings R1–R10','R8 unsupported; R6/R9 not reproducible; R5 partly policy','6 fixes (R1, R2, R4, R5, R7, R10)','Red→green tests, curl, DAST'],
['5','Claude Opus 5.5','Run SAST, DAST and SCA and build the threat model','Tool outputs, checklist','ESLint warning was a false positive','None needed (classified)','sast_code_eslint.txt, npm audit'],
['6','same','Draft this report from the evidence files','Report text, tables, screenshots','Timings are agent timings, not human ones (stated in 7.1)','Wording reviewed by me','evidence/ folder'],
])}
<h3>9.1 Human verification checklist</h3>
<ul>
<li>☐ I cloned the repository and ran <code>npm test</code> in code-based (expect 16/16).</li>
<li>☐ I ran <code>node tests/shared-suite.mjs code</code> and <code>lowcode</code> (expect 15/15 each).</li>
<li>☐ I opened both UIs and repeated T01, T04 and T14 by hand.</li>
<li>☐ I read the review classifications (Task #05) and agree with the accept/reject decisions.</li>
</ul>
<h2>10. Deliverables and file index</h2>
{table(['Deliverable','Where'],[
['Report (this PDF)','Software Engineering - Assignment #06 - Turarbek Nurassyl.pdf'],
['Source code, code-based','repository: code-based/'],
['Low-code export','repository: lowcode/userdir/flows.json, settings.js, http-guard.js'],
['Test suite and security scripts','repository: tests/'],
['Raw evidence (test runs, audits, screenshots, time log)','repository: evidence/'],
['Repository',ph(REPO,'GitHub repository link')],
])}
""")

doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{''.join(H)}</body></html>"
open('/home/claude/a06/report/report.html', 'w').write(doc)
print('ok words', wd, wr, 'figs', fig.n)
