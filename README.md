# Smart Campus Room Availability Checker: code-based vs low-code (Practice #12)

The same feature built twice against one contract, then compared with the same eight tests.

| Folder | What it is |
|---|---|
| `code/` | Code-based solution. `src/booking.ts` is the rule engine reused from Practices #06–#09 and Assignment #05; `src/contract.ts` adds validation and the reason codes; `src/ui.ts` only displays. `index.html` is the built single-file page. |
| `lowcode/` | Appsmith solution: `Rules.js` is the JS Object pasted into Appsmith; screenshots of the app are in `shots/`. |
| `shots/` | Screenshots and test output for both solutions. |
| `Report_Practice12_Demchenko_Alexandr.pdf` | Report: contract, test table, effort, security checklist, comparison matrix, recommendation, AI use. |

## Common contract
- Inputs: start time (`HH:MM`), duration (whole minutes), blocked flag, fictional bookings (room A-101, booking 10:00–11:00, current time fixed at 09:00).
- Outputs: `available` (boolean), `reasonCode` (`OK`, `INVALID_INPUT`, `PAST_START`, `INVALID_DURATION`, `ENDS_AFTER_MIDNIGHT`, `ROOM_BLOCKED`, `OVERLAP`) and a visible message.

## Run the code-based tests
```
cd code
npx tsx --test src/contract.test.ts
```
Open `code/index.html` in a browser for the page.
