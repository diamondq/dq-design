# P-C37 `init` skips the example change, the example design and the instruction section a project already has

Summary: P-C37 Status: open Scope: TC Desc: Stop `dq-design init` writing an example change when changes exist, an example design layer when design documents exist, and a dq-design section into an instruction file that already has one.

- *Created:* 2026-12-10
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-10, after `init` was run by mistake in this repository (which already has a `dq-design.toml`, `design/README.md`, 36 changes under `design/changes/` and a `CLAUDE.md` that already tells the agent to use the `dq-design` skill). It wrote three things that were not wanted:

1. **An example change.** `design/changes/2026/P-C1-example-change.md`, although the project already had changes (and `P-C1` is an id this project already uses). `TC-D7` says `init` writes one open example change so a new project has something to rewrite; that only makes sense when there are no changes yet.
2. **An example design layer.** `design/example/design.md`, although the project already had design documents. The starter subsystem is there to show a new project the shape; a project with design documents does not need it, and the folder was not in the README table either.
3. **A dq-design section in `CLAUDE.md`.** `init` found no `<!-- dq-design:begin -->` marker, so it appended its section (`TC-D28`, `src/dq_design/instructions.py`), although `CLAUDE.md` already had a hand-written part that points to the `dq-design` skill. The marker is the only test today.

`TC-D30` (6) already says that in a repository with a `dq-design.toml`, `init` "asks nothing and fills in what is missing". It does not say what counts as missing for these three, and `init_project` in `src/dq_design/cli.py` writes the starter files whenever their own path is free, whatever else exists.

Why it is needed: running `init` again must be idempotent (`TC-D2`, `TC-D3`: a repeated run changes nothing). Added by the user on 2026-12-10. It is not today, because each starter file is kept only when its own path exists. Once a project has renamed the example change, replaced `design/example/` with its own subsystem or deleted either, the next `init` writes the example back, and a section that was written by hand is written a second time. Whether something exists has to be judged from what the project has (changes, design documents, a dq-design section), not from the path of the starter file.

Intention: when the project already has what a starter file is there to demonstrate, `init` leaves it out and says so in one line (as it does for a kept file), and a repeated run changes nothing, including after the project has edited, renamed or deleted every starter file.

## Questions to settle when accepted

1. What counts as "changes already exist" for the example change: any `*.md` file under the changes folder, or any change in any year, or a change with an id? And does the same test hold when the changes folder is missing but `design.md` files exist?
2. What counts as "design documents already exist" for the example layer: any `design.md` or `implementation.md` under the docs folder, or a README table that already has a subsystem row? Does a layer or subsystem the user named in the answers still get written when others exist, or does an existing tree mean the layer and subsystem questions are not asked at all (`TC-D30` (6) asks nothing for an existing project)?
3. How does `init` know an instruction file "already has a dq-design section" when the text was written by hand and has no marker: the markers only (today), or also any mention of the `dq-design` skill or the `dq-design` command in the file? A wider test risks missing a file that only mentions the tool in passing; a narrower one repeats what happened here.
4. When `init` finds such a mention without the markers, does it write nothing and print a line telling the user to wrap the text in the markers if they want `init` to keep it up to date?
5. What does a first run in an empty project do on its second run when the user has meanwhile deleted the example change and the example design (and so the project has neither changes nor design documents)? Is writing them again acceptable, or must `init` remember that it ran (for example by the `dq-design.toml` it wrote)? The idempotence above argues that a `dq-design.toml` means "initialised" and the starter files are never written again. How an initialised project supplies its answers instead of taking defaults is `P-C38`; the two changes meet here, so settle the order they are taken on in.
6. Does this change `TC-D7` and `TC-D28` (a decision that extends them) or `TC-D30` (6), which is where "fills in what is missing" is defined?
