# P-C10 JavaScript and TypeScript tests

Summary: P-C10 Status: open Scope: CS Desc: A JS/TS adapter finds tests (it, test, .skip) whose decision id sits in the test's name string, not in a function name.

- *Created:* 2026-12-06
- *Spawned:*
- *Outcome:*

Left over from Phase B steps 4 and 5: the test-name rule (`CS-D4`) matches function names, and a JS/TS test is a
string, so the adapter needs a different hook. Deferred by the user on 2026-12-06; reopened on 2026-12-08 after the
`mobiley` migration hit this gap on its web UI subsystem.

## Questions to settle when accepted

None.
