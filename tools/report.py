"""Builds the Practice #12 report from evidence files. Low-code results come from lowcode.json (filled from the student's screenshots)."""
import base64, html, json, os, re

P = '/home/claude/p12/'
LC = json.load(open(P + 'lowcode.json', encoding='utf8')) if os.path.exists(P + 'lowcode.json') else {}


def mark(t):
    return f'<mark>⟦{html.escape(t)}⟧</mark>'


def table(head, rows, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def img(path, cap, width='100%'):
    if not os.path.exists(path):
        return f'<p>{mark(cap)}</p>'
    ext = 'png' if path.endswith('.png') else 'jpeg'
    b64 = base64.b64encode(open(path, 'rb').read()).decode()
    return f'<figure><img src="data:image/{ext};base64,{b64}" style="width:{width}"/><figcaption>{cap}</figcaption></figure>'


code_rows = [l.split(' | ') for l in open(P + 'shots/code-ui-tests.txt', encoding='utf8').read().splitlines()[1:] if l.startswith('T')]
cases = {
    'T1': ('Valid free interval', '11:30', '60', 'off', 'Available [OK]'),
    'T2': ('Overlap with existing booking', '10:30', '60', 'off', 'Unavailable [OVERLAP]'),
    'T3': ('Blocked room', '11:30', '60', 'on', 'Unavailable [ROOM_BLOCKED]'),
    'T4': ('Duration = 0', '11:30', '0', 'off', 'Validation error [INVALID_DURATION]'),
    'T5': ('Duration = 121', '11:30', '121', 'off', 'Validation error [INVALID_DURATION]'),
    'T6': ('Past start time', '08:00', '60', 'off', 'Validation error [PAST_START]'),
    'T7': ('Adjacent, touches 11:00', '11:00', '60', 'off', 'Available [OK]'),
    'T8': ('Bookings unchanged after checks', 'after T1–T7', '', '', 'Still 10:00–11:00'),
}
code_obs = {r[0]: (r[-2], r[-1].strip()) for r in code_rows}
lc_obs = LC.get('tests', {})
test_rows = []
code_pass = lc_pass = 0
for t, (name, s, d, b, exp) in cases.items():
    co, cr = code_obs[t]
    code_pass += cr == 'PASS'
    lo = lc_obs.get(t)
    if lo:
        lc_pass += lo['result'] == 'PASS'
        lcell = f"{html.escape(lo['observed'])} <b>{lo['result']}</b>"
    else:
        lcell = mark('student screenshot pending')
    test_rows.append([t, name, f'<code>{s}</code>', f'<code>{d}</code>', b, exp, f'{html.escape(co)} <b>{cr}</b>', lcell])

lc_total = f'{lc_pass} / 8' if len(lc_obs) == 8 else mark('? / 8')
lc_minutes = LC.get('minutes')
lc_time = f'{lc_minutes} min (student, measured)' if lc_minutes else mark('student minutes')
lc_link = LC.get('link')
lc_link_html = f'<code>{html.escape(lc_link)}</code>' if lc_link else mark('Appsmith deployed link')
lc_notes = LC.get('notes', '')

unit = open(P + 'shots/code-unit-tests.txt', encoding='utf8').read()
unit_sum = ' · '.join(l[2:] for l in unit.splitlines() if re.match(r'# (tests|pass|fail) ', l))

lc_shots = ''
for t in ['editor'] + list(cases)[:3] + ['T4-defect'] + list(cases)[3:7] + ['xss', 'deployed']:
    f = P + f'shots/lowcode-{t}.png'
    if os.path.exists(f):
        lc_shots += img(f, f'Low-code (Appsmith), {t}' + (' (also T8: Bookings line unchanged)' if t == 'T7' else ''), '78%')
if not lc_shots:
    lc_shots = f'<p>{mark("Appsmith screenshots")}</p>'

body = f'''
<h1>AI-Driven Software Engineering, Practice #12<br/>Code-based versus low-code: Smart Campus Room Availability Checker</h1>
{table(['Item', 'Details'], [
    ['Student', 'Demchenko Alexandr, ID 24B031013'],
    ['Class', 'Thursday, 13:00–16:00, 26 November 2026'],
    ['AI tool', 'Claude, model Opus 5.5 (<code>claude-opus-5-5</code>), Claude app with a Linux workspace'],
    ['Code-based', 'TypeScript, rule engine reused from Practices #06–#09 and Assignment #05; live page: <code>https://claude.ai/artifact/Qs6VUEq9vb8DdyNWTnN4cS</code>'],
    ['Low-code', f'Appsmith Cloud, free plan; deployed app: {lc_link_html}'],
    ['Repository', '<code>github.com/PhoenixJustCode/smart-campus-practice12</code> (source, screenshots, this report)'],
])}

<h2>1. Baseline (Task #01)</h2>
<p>Starting point: the final code-based checker from Assignment #05 (git tag <code>v4-submission</code>). Its booking data is room A-101 with one booking 10:00–11:00, a fixed current time of 09:00, and a blocked room C-310. On the student's Mac it passed 68/68 Vitest tests, typecheck, lint and build on 21 November. The baseline screenshot from that run is below. The booking rules were not changed for either approach: the code-based solution imports <code>src/booking.ts</code> unchanged, and the Appsmith rules implement the same conditions.</p>
{img('/home/claude/a05/mac/screenshot-1-a101.png', 'Baseline (Assignment #05 final, student\'s Mac): A-101, 11:00–12:00, Available', '60%')}

<h2>2. Shared contract (Task #02)</h2>
<p><b>User story.</b> As a student, I want to check whether a campus room is free for a start time and duration, so that I can choose a valid booking time.</p>
{table(['ID', 'Acceptance criterion'], [
    ['AC1', 'Start time must be in the future (strictly after the current time, 09:00).'],
    ['AC2', 'Duration must be greater than zero and at most 120 minutes.'],
    ['AC3', 'Overlapping bookings are unavailable; a booking that only touches an existing one is allowed.'],
    ['AC4', 'A blocked room is unavailable.'],
    ['AC5', 'Display a clear decision without changing existing bookings.'],
    ['AC6', 'Invalid input receives understandable feedback.'],
])}
{table(['', 'Definition'], [
    ['Inputs', 'start time (<code>HH:MM</code> text); duration (whole minutes); blocked flag (on/off); fictional bookings: room A-101, <code>[{{start: 600, end: 660}}]</code> = 10:00–11:00; fixed current time 540 = 09:00'],
    ['Outputs', '<code>available</code> (boolean); <code>reasonCode</code>; visible message'],
    ['Reason codes, in priority order', '<code>INVALID_INPUT</code> (not HH:MM or not a whole number) → <code>PAST_START</code> → <code>INVALID_DURATION</code> → <code>ENDS_AFTER_MIDNIGHT</code> → <code>ROOM_BLOCKED</code> → <code>OVERLAP</code>; otherwise <code>OK</code>'],
    ['Validation errors', 'T4–T6 are reported with <code>available = false</code> and a validation reason code, so the student sees why the input is wrong'],
])}
<p>The test inputs below were fixed before either implementation was written. Both implementations use the same inputs, codes and message texts.</p>

<h2>3. Code-based solution (Task #03)</h2>
{table(['Layer', 'File', 'Responsibility'], [
    ['Validation', '<code>code/src/contract.ts</code> <code>validateRequest</code>', 'HH:MM and whole-minute parsing, past start, duration 1–120 (AC1, AC2, AC6)'],
    ['Availability calculation', '<code>code/src/booking.ts</code> <code>getBookingViolations</code> (reused, unchanged) via <code>checkRequest</code>', 'Ends by 24:00, blocked, overlap with touching allowed (AC3, AC4, AC5)'],
    ['Display', '<code>code/src/ui.ts</code> + <code>index.html</code>', 'Reads the form, renders decision, reason code and message; hides an old result when the input changes'],
])}
<p>The bookings are frozen (<code>Object.freeze</code>), so a check cannot change them (AC5). The page works at desktop and 375 px width with no horizontal scroll (measured). It was published as a live page. Unit tests (<code>npx tsx --test src/contract.test.ts</code>): <b>{unit_sum}</b>: the 8 shared cases plus 6 edge cases.</p>
<div style="display:grid;grid-template-columns:1.6fr 1fr;gap:10px">
{img(P + 'shots/code-T2.png', 'Code-based, desktop: T2 overlap')}
{img(P + 'shots/code-mobile.png', 'Code-based, 375 px phone width')}
</div>

<h2>4. Low-code solution (Task #04)</h2>
<p>Built in Appsmith Cloud (free plan) by the student:</p>
<ul>
<li>widgets: <code>StartInput</code> (text), <code>DurationInput</code> (number), <code>BlockedSwitch</code>, <code>CheckButton</code>, <code>ResultText</code> and <code>BookingsText</code>;</li>
<li>the same fictional booking and rules, in one JS Object <code>Rules</code> (<code>lowcode/Rules.js</code>);</li>
<li>the button runs <code>storeValue('result', Rules.check(StartInput.text, DurationInput.text, BlockedSwitch.isSwitchedOn))</code>, and the text widget shows decision, reason code and message.</li>
</ul>
<p><b>Script use, and what the platform could not do visually.</b> The rules are a small script (about 30 lines), because Appsmith's visual settings have no built-in way to compare a time interval against a list of bookings. Widget validation could check that duration is between 1 and 120, but not overlap or past start. The script is therefore written as a JS Object, which Appsmith allows. Everything else (layout, bindings, deploy) was done visually. {html.escape(lc_notes)}</p>
<p><b>Status:</b> {('<b>built and run in Appsmith</b>; results below are from the student\'s screenshots.' if len(lc_obs) == 8 else mark('built / partially built: fill from screenshots'))}</p>
{lc_shots}

<h2>5. Identical tests (Task #05)</h2>
{table(['Test', 'Case', 'Start', 'Duration', 'Blocked', 'Expected', 'Code-based observed', 'Low-code observed'], test_rows)}
<p>Code-based results come from driving the page in headless Chromium (<code>tools/ui-tests.mts</code>) and match the unit tests. Low-code results come from the student\'s screenshots of the Appsmith app.</p>

<h2>6. Engineering effort (Task #06)</h2>
{table(['', 'Code-based', 'Low-code'], [
    ['Setup', 'None: existing engine and tooling reused', lc_time],
    ['Implementation', 'About 4 min (15:13–15:17 by file timestamps), done by the AI; the rule engine itself took four earlier practices', 'Included above; the JS Object was pre-written and pasted'],
    ['Debugging', '0 min: first run of all tests passed', mark('student') if not LC.get('debug') else html.escape(LC['debug'])],
    ['Testing', 'Automated: 14 unit tests + 8 UI cases in about 1 s', 'Manual: 8 cases clicked and screenshotted'],
    ['Acceptance tests passed', f'{code_pass} / 8', lc_total],
    ['Unresolved defects', '0 found', html.escape(LC.get('defects', '')) or mark('student')],
    ['Review and version control', 'Plain text files in git; every change is a reviewable diff', 'Changes live inside the platform; Appsmith Git sync exists but was not set up; the JS Object was copied into the repository by hand'],
    ['Export', 'Source plus one static HTML file, runs anywhere', 'App export is an Appsmith JSON file that only Appsmith can run'],
])}
<p><b>Measured versus impression.</b> Measured: test counts, minutes, overflow at 375 px. Impressions, not measured:</p>
<ul>
<li>Appsmith is quicker to lay out a form;</li>
<li>it gets awkward as soon as logic grows beyond simple bindings.</li>
</ul>
<p>The code-based time is not comparable as human effort: an AI wrote it from an existing engine, while the student built the low-code screen by hand.</p>

<h2>7. Security review (Task #07, Lecture #12)</h2>
{table(['Check', 'Code-based', 'Low-code (Appsmith)'], [
    ['Injection / XSS (SAST view)', 'No SQL or backend. Output written with <code>textContent</code>; no <code>innerHTML</code>, <code>eval</code> or <code>fetch</code> in <code>ui.ts</code>. Inputs parsed with strict regexes', 'No datasource or query, so no SQL injection path. Text widgets render bound values as text. The JS Object only reads widget values'],
    ['Input validation', 'Server-free, client-only; fine for a read-only checker, but would need repeating on a server if bookings were ever saved', 'Same rules in the JS Object; widget-level validation not relied on'],
    ['Permissions and sharing', 'Live page is private until shared from its Share menu', 'App is private to the workspace until shared or made public; workspace access is controlled by Appsmith roles'],
    ['Secrets and connectors', 'None; no API keys, no network calls', 'None; no datasource or connector was added. Secrets would sit in Appsmith datasources and must never be put into a JS Object or a screenshot'],
    ['Dependencies (SCA view)', 'Owner updates dependencies; Assignment #05 <code>npm audit</code> found 25 advisories in dev tooling. This page bundles no third-party runtime code', 'Platform updates are Appsmith\'s responsibility on Cloud; we cannot audit or pin its components'],
    ['Runtime checks (DAST view, safe and manual)', 'Typed <code>Typed <code>&lt;b&gt;x&lt;/b&gt;</code> and <code>"; DROP</code> as start time: rejected with <code>INVALID_INPUT</code>, nothing rendered as HTML (checked below)lt;bTyped <code>&lt;b&gt;x&lt;/b&gt;</code> and <code>"; DROP</code> as start time: rejected with <code>INVALID_INPUT</code>, nothing rendered as HTML (checked below)gt;xTyped <code>&lt;b&gt;x&lt;/b&gt;</code> and <code>"; DROP</code> as start time: rejected with <code>INVALID_INPUT</code>, nothing rendered as HTML (checked below)lt;/bTyped <code>&lt;b&gt;x&lt;/b&gt;</code> and <code>"; DROP</code> as start time: rejected with <code>INVALID_INPUT</code>, nothing rendered as HTML (checked below)gt;</code>, <code>Typed <code>&lt;b&gt;x&lt;/b&gt;</code> and <code>"; DROP</code> as start time: rejected with <code>INVALID_INPUT</code>, nothing rendered as HTML (checked below)lt;img onerrorTyped <code>&lt;b&gt;x&lt;/b&gt;</code> and <code>"; DROP</code> as start time: rejected with <code>INVALID_INPUT</code>, nothing rendered as HTML (checked below)gt;</code> and <code>"; DROP TABLE</code> as start time: each rejected with <code>INVALID_INPUT</code>; 0 injected elements in the result (<code>shots/code-dast.txt</code>)', mark('student: type <b>x</b> into Start, press Check, screenshot') if not LC.get('dast') else html.escape(LC['dast'])],
    ['Out of scope', 'No scanning of third-party services was done', 'Appsmith Cloud itself was not scanned (no authorization)'],
])}

<h2>8. Comparison matrix</h2>
{table(['Criterion', 'Code-based', 'Low-code'], [
    ['Functional tests', f'<b>{code_pass} / 8</b>', f'<b>{lc_total}</b>'],
    ['Build and repair time', 'About 4 min (AI-written; 0 repairs)', lc_time],
    ['Customization', 'Full: any rule, layout, message', 'Layout from widgets; rules needed a script'],
    ['Security controls', 'Fully owned and reviewable; output via <code>textContent</code>; no backend', 'Platform roles and sharing; platform internals not inspectable'],
    ['Versioning / portability', 'git diffs; static HTML runs anywhere', 'Platform-specific JSON export; Git sync available but not used'],
    ['Ongoing cost', '$0: any static hosting', '$0 on the free plan; paid tiers for more users or features'],
])}
<p><b>Recommendation.</b> Keep the Smart Campus checker <b>code-based</b>. The rule logic is the product here: overlap, boundaries and validation order. In code it is versioned, tested automatically (14 unit tests in about 1 s) and portable. Low-code fits a quick internal form or admin screen over an existing datasource, and the same rules still had to be written as a script.</p>

<h2>9. AI use and reflection</h2>
<p><b>What the AI did.</b> Claude wrote:</p>
<ul>
<li>the contract;</li>
<li>the code-based solution and its tests;</li>
<li>the Appsmith <code>Rules</code> script and the build instructions;</li>
<li>this report.</li>
</ul>
<p>I built and ran the Appsmith app myself, following those instructions, and took its screenshots. The prompt was the practice slides plus "сделай" ("do it").</p>
<p><b>Reflection.</b> The AI's main value was keeping both versions on one contract. It wrote the Appsmith script and tested it in Node with the same eight inputs before I pasted it, so differences between the versions would point to the platform, not to two different rule sets. It also stopped the comparison from being unfair in a hidden way: the code-based minutes are AI time on an existing engine, and the report says so instead of claiming code is "faster". I verified the low-code results myself in the browser. The code-based results are verified by automated tests and a headless browser run, not by me clicking.</p>
<p><b>Simulated or incomplete low-code behavior:</b> {html.escape(LC.get('incomplete', '')) or mark('none / list')}</p>
'''

css = '''
@page{size:A4;margin:15mm 15mm 17mm}
*{box-sizing:border-box}
body{font:9.8pt/1.45 Inter,"Helvetica Neue",Arial,sans-serif;color:#1f2937;margin:0}
h1{font-size:17pt;line-height:1.2;margin:0 0 10px;color:#14344a}
h2{font-size:13pt;margin:16px 0 6px;color:#14344a;border-bottom:1px solid #dbe3ea;padding-bottom:3px;break-after:avoid}
p{margin:5px 0 7px}
table{border-collapse:collapse;width:100%;margin:7px 0 10px;font-size:8.4pt}
tr{break-inside:avoid}
th{background:#eef3f6;text-align:left;font-weight:600}
th,td{border:1px solid #d5dde4;padding:3px 5px;vertical-align:top}
code{font:7.9pt "DejaVu Sans Mono",Menlo,monospace;background:#f3f5f8;padding:0 2px;border-radius:2px;overflow-wrap:anywhere}
figure{margin:7px 0 10px;text-align:center;break-inside:avoid}
figure img{border:1px solid #dbe3ea;border-radius:3px}
figcaption{font-size:8.3pt;font-weight:600;color:#475569;margin-top:3px}
mark{background:#fff0a8;padding:0 2px}
ul{margin:4px 0 8px;padding-left:18px}
li{margin:2px 0}
'''
open(P + 'report.html', 'w', encoding='utf8').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Practice 12</title><style>{css}</style></head><body>{body}</body></html>')
print('open markers:', body.count('⟦'), '| low-code tests:', len(lc_obs))
