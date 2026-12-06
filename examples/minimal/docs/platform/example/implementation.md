# Example: implementation

*Subsystem `PX` (example). Design: `design.md`. Implementation item IDs are `PX-I<n>`.*

*Status:* in progress  (as of 2026-12-06)

This file is a worked example of the implementation file (see `docs/conventions.md` in the dq-design repository). It holds
the plan, the status and the traceability, never a decision: it cites ids and the reader follows them.

## Reading list

The decisions an implementer must read, in order, and nothing else: `PX-D1`, `PX-D2`.

## Seams

- *Needs:* nothing from another subsystem yet.
- *Offers:* a service that runs at most once at a time.

## Items

### PX-I1 Single instance

Summary: PX-I1 Status: done Blocked By: Desc: A second start of the service is refused while one is running.

- *Covers:* `PX-D2`
- *Deliverables:*
  - Code: `core/src/service.py`
  - Unit tests: `core/tests/test_service.py` (`px_d2_*`)
  - Manual: `none: nothing a user sees changes`
- *Done when:*
  - starting the service twice fails the second time with a message, and the test says so
- *Depends on items:* nothing
- *Evidence:* `core/src/service.py`, `core/tests/test_service.py` (passing)

### PX-I2 Startup message

Summary: PX-I2 Status: blocked Blocked By: PX-Q1 Desc: The service says that it started and on which port.

- *Covers:* `PX-D1`
- *Deliverables:*
  - Code: `core/src/service.py`
  - Unit tests: `core/tests/test_service.py` (`px_d1_*`)
  - Manual: `none: nothing a user sees changes`
- *Done when:*
  - the start prints one line naming the port, and the test says so
- *Depends on items:* `PX-I1`
- *Evidence:*
- *Known gaps:*
  - the port is a stand-in until the question is answered `[tracked: PX-Q1]`

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `PX-D1` | `PX-I2` | `px_d1_*` |
| `PX-D2` | `PX-I1` | `px_d2_*` |
