# P-C14 Cite another project's items

Summary: P-C14 Status: open Scope: project Desc: A design can cite an item of another project in an explicit form, such as healthly-PS-D21, which the tool understands instead of silently skipping.

- *Created:* 2026-12-06
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-06, after `P-C5`: dq-design's design cites healthly's decisions (PS-D21, PS-D27) and
commits, and other projects will cite each other's designs too.

Today an id whose prefix is no subsystem of the project is skipped everywhere except the manual check (`CS-D1`,
`P-C11`). That keeps another project's ids from being findings, but it also hides a mistyped prefix of one's own
(`CZ-D3` for `CX-D3`), and nothing says which project an id belongs to.

A first idea for the form: `<project>-<id>`, so `healthly-PS-D21` (the id keeps its own grammar: layer, subsystem,
kind letter, number), and `healthly-P-C3` for a change. The points to decide when this is taken on are listed below.

## Questions to settle when accepted

1. Is the project name any lower-case word, or must it be listed in the settings (a `[projects]` table naming each
   project, perhaps with a path to a local checkout or a URL for links in the overview)?
2. Is a listed project with a local checkout checked (the cited id exists and is not superseded there), and what
   happens when the checkout is missing (no finding, or a notice)?
3. Once the explicit form exists, does a bare id with an unknown prefix become a finding? It would be a new kind and
   need a switch (`TR-D5`).
4. How does it fit the source scan (comments and test names in code) and the `Spawned:` and `Blocked By` fields (can
   an item wait on another project's question?)?
