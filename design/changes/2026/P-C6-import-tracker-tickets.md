# P-C6 Import tracker tickets

Summary: P-C6 Status: deferred Scope: project Desc: Issues in GitHub or GitLab appear as changes, so a ticket's design work is traced like an idea's.

- *Created:* 2026-12-06
- *Spawned:* `MI-Q1`, `MI-Q2`, `CX-D7`
- *Outcome:*

Not part of `P-C3`, but its design allows it. Later, an optional `Ticket: github#123` field links a change to a tracker
issue, and a separate command (`dq-design sync github|gitlab`, standard library `urllib`; the checker itself never
touches the network, `CX-D7`) imports tickets one way: the tracker owns title, body and open or closed; the docs own
scope, status and links. Open before starting: `MI-Q1` and `MI-Q2`.

## Questions to settle when accepted

None.
