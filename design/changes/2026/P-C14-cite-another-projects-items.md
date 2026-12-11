# P-C14 Cite another project's items

Summary: P-C14 Status: done Scope: project Desc: A design can cite an item of another project in an explicit form, such as healthly-PS-D21, which the tool understands instead of silently skipping.

- *Created:* 2026-12-06
- *Spawned:* `MC-D7`, `MC-D8`, `MI-D20`, `CX-D20`, `CS-D10`, `TC-D34`, `MC-I3`, `MI-I10`, `CX-I13`, `CS-I7`, `TC-I29`
- *Outcome:* A project lists other projects in `[projects]` and cites their ids as `<project>-<id>` (`MC-D7`, `MI-D20`); a git-ignored `dq-design.local.toml` holds per-machine settings such as a checkout `path` (`MC-D8`, `TC-D34`); a cited id is checked against a local checkout, and a bare unknown prefix is a default-on finding in the docs, the manual and the source (`CX-D20`, `CS-D10`).

Raised by the user on 2026-12-06, after `P-C5`: dq-design's design cites healthly's decisions (healthly-PS-D21, healthly-PS-D27) and
commits, and other projects will cite each other's designs too.

Today an id whose prefix is no subsystem of the project is skipped everywhere except the manual check (`CS-D1`,
`P-C11`). That keeps another project's ids from being findings, but it also hides a mistyped prefix of one's own
(a `CZ` for the `CX` of a decision), and nothing says which project an id belongs to.

A first idea for the form: `<project>-<id>`, so `healthly-PS-D21` (the id keeps its own grammar: layer, subsystem,
kind letter, number), and `<project>-P-C3` for a change. The points to decide when this is taken on are listed below.

## Questions to settle when accepted

1. *(settled by MC-D7)* Is the project name any lower-case word, or must it be listed in the settings (a `[projects]` table naming each
   project, perhaps with a path to a local checkout or a URL for links in the overview)?
2. *(settled by CX-D20)* Is a listed project with a local checkout checked (the cited id exists and is not superseded there), and what
   happens when the checkout is missing (no finding, or a notice)?
3. *(settled by CX-D20)* Once the explicit form exists, does a bare id with an unknown prefix become a finding? It would be a new kind and
   need a switch (`TR-D5`).
4. *(settled by MI-D20)* How does it fit the source scan (comments and test names in code) and the `Spawned:` and `Blocked By` fields (can
   an item wait on another project's question?)?

Answered 2026-12-10: (1) the name must be listed in a `[projects]` table with `path` and `url`; (2) a listed project with
a checkout is checked, and a missing checkout gives no finding; (3) a bare unknown prefix becomes a finding that is on
by default; (4) the form fits the source scan, and `Spawned:` and `Blocked By` may not hold another project's id. The
user also asked for a git-ignored `dq-design.local.toml` merged over `dq-design.toml` for per-machine settings, with no
restriction on what it may set (`MC-D8`, `TC-D34`).
